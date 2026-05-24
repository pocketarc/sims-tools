"""Global resource index across all Sims 2 .package files.

Outfit extraction needs three lookup paths:
  - OBJD-by-GUID:  career BCONs reference outfits by 32-bit OBJD GUID.
  - TGI4-by-key:   3IDR entries and FileLinks reference resources by
                   (type, group, instance, instance_hi).
  - name lookup:   scene graph resources (SHPE → GMND, TXMT → TXTR, etc.)
                   reference each other by their cSGResource name string.

Building these indices means walking every package once and decompressing
the relevant resource types. The result is pickled to `data/package_index.bin`
so subsequent extractor runs load it in ~50ms instead of rebuilding.

Pickle cache invalidates on a mismatched (game_root, file count, total size)
tuple. Bump CACHE_VERSION if the index schema changes.
"""

from __future__ import annotations
import pickle
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

from sims2_dbpf import (
    read_package,
    extract_scenegraph_name,
    parse_objd,
    TYPE_OBJD,
    TYPE_CRES,
    TYPE_SHPE,
    TYPE_GMND,
    TYPE_GMDC,
    TYPE_TXMT,
    TYPE_TXTR,
)


CACHE_VERSION = 1
SCENEGRAPH_TYPES = (TYPE_CRES, TYPE_SHPE, TYPE_GMND, TYPE_GMDC, TYPE_TXMT, TYPE_TXTR)


@dataclass
class PackageIndex:
    # Cache invalidation tuple: (game_root_str, package_count, total_size_bytes)
    fingerprint: tuple[str, int, int] = ("", 0, 0)

    # (type_id, group_id, instance_id, instance_hi) → package path (relative to game_root)
    by_tgi: dict[tuple[int, int, int, int], str] = field(default_factory=dict)

    # cSGResource name → (type_id, group_id, instance_id, instance_hi)
    # (limited to scenegraph types: CRES/SHPE/GMND/GMDC/TXMT/TXTR)
    by_name: dict[str, tuple[int, int, int, int]] = field(default_factory=dict)

    # OBJD internal GUID (offset 0x5C in OBJD body) → (package path, group_id)
    objd_by_guid: dict[int, tuple[str, int]] = field(default_factory=dict)

    # (group_id, type_id) → list of TGI4 — useful for sibling lookups
    by_group_type: dict[tuple[int, int], list[tuple[int, int, int, int]]] = field(default_factory=dict)


def _fingerprint(game_root: Path) -> tuple[str, int, int]:
    packages = sorted(game_root.rglob("*.package"))
    total_size = sum(p.stat().st_size for p in packages)
    return (str(game_root), len(packages), total_size)


def _build(game_root: Path) -> PackageIndex:
    idx = PackageIndex(fingerprint=_fingerprint(game_root))
    start = time.time()
    pkg_count = 0
    for pkg_path in sorted(game_root.rglob("*.package")):
        pkg_count += 1
        rel = str(pkg_path.relative_to(game_root))
        try:
            pkg = read_package(pkg_path)
        except Exception as e:
            print(f"  ! skip {rel}: {e}", file=sys.stderr)
            continue

        for r in pkg.resources:
            tgi = (r.type_id, r.group_id, r.instance_id, r.instance_hi)

            if r.type_id == TYPE_OBJD:
                try:
                    info = parse_objd(r.data())
                    guid = info.get("guid")
                    if guid:
                        # First-seen package wins (Base shadows EP1, etc.)
                        idx.objd_by_guid.setdefault(guid, (rel, r.group_id))
                except Exception:
                    pass

            elif r.type_id in SCENEGRAPH_TYPES:
                # Always remember the TGI → package mapping for SG resources.
                # (We need package paths to resolve 3IDR / FileLinks references.)
                idx.by_tgi.setdefault(tgi, rel)
                key = (r.group_id, r.type_id)
                idx.by_group_type.setdefault(key, []).append(tgi)
                try:
                    name = extract_scenegraph_name(r.data())
                    if name:
                        idx.by_name.setdefault(name, tgi)
                except Exception:
                    pass

            else:
                # Still record TGI for other types — needed for 3IDR sibling
                # walks (3IDR and CPF live in the OBJD's group).
                idx.by_tgi.setdefault(tgi, rel)
                key = (r.group_id, r.type_id)
                idx.by_group_type.setdefault(key, []).append(tgi)

        if pkg_count % 50 == 0:
            elapsed = time.time() - start
            print(f"  ... {pkg_count} packages indexed ({elapsed:.1f}s)", file=sys.stderr)

    elapsed = time.time() - start
    print(f"Indexed {pkg_count} packages in {elapsed:.1f}s "
          f"({len(idx.by_tgi):,} TGI, {len(idx.by_name):,} names, {len(idx.objd_by_guid):,} OBJDs)",
          file=sys.stderr)
    return idx


def build_or_load(game_root: Path, cache_path: Path) -> PackageIndex:
    """Load the cached PackageIndex if fresh, otherwise rebuild and save it."""
    expected = _fingerprint(game_root)
    if cache_path.exists():
        try:
            with open(cache_path, "rb") as f:
                version, idx = pickle.load(f)
            if version == CACHE_VERSION and idx.fingerprint == expected:
                return idx
            print(f"Cache stale (version or fingerprint mismatch), rebuilding...", file=sys.stderr)
        except Exception as e:
            print(f"Cache load failed ({e}), rebuilding...", file=sys.stderr)

    idx = _build(game_root)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    with open(cache_path, "wb") as f:
        pickle.dump((CACHE_VERSION, idx), f, protocol=pickle.HIGHEST_PROTOCOL)
    return idx


class PackageCache:
    """Keeps recently-opened Package objects in memory to avoid repeated reads."""

    def __init__(self, game_root: Path, max_size: int = 16):
        self.game_root = game_root
        self.max_size = max_size
        self._cache: dict[str, object] = {}
        self._order: list[str] = []

    def get(self, rel_path: str):
        if rel_path in self._cache:
            # LRU bump
            self._order.remove(rel_path)
            self._order.append(rel_path)
            return self._cache[rel_path]
        pkg = read_package(self.game_root / rel_path)
        self._cache[rel_path] = pkg
        self._order.append(rel_path)
        if len(self._order) > self.max_size:
            evict = self._order.pop(0)
            del self._cache[evict]
        return pkg


def fetch_resource(idx: PackageIndex, cache: PackageCache, tgi: tuple[int, int, int, int]):
    """Return the Resource matching the given TGI4 across the indexed packages."""
    pkg_path = idx.by_tgi.get(tgi)
    if pkg_path is None:
        return None
    pkg = cache.get(pkg_path)
    for r in pkg.resources:
        if (r.type_id, r.group_id, r.instance_id, r.instance_hi) == tgi:
            return r
    return None


def fetch_by_name(idx: PackageIndex, cache: PackageCache, name: str):
    """Return the Resource whose cSGResource name matches the given string."""
    tgi = idx.by_name.get(name)
    if tgi is None:
        return None
    return fetch_resource(idx, cache, tgi)


if __name__ == "__main__":
    game = Path.home() / "htdocs" / "sims2" / "The Sims 2 Legacy Collection"
    if len(sys.argv) > 1:
        game = Path(sys.argv[1])
    cache_path = Path(__file__).resolve().parent / "data" / "package_index.bin"
    idx = build_or_load(game, cache_path)
    print(f"\nIndex stats:")
    print(f"  fingerprint: {idx.fingerprint}")
    print(f"  by_tgi entries: {len(idx.by_tgi):,}")
    print(f"  by_name entries: {len(idx.by_name):,}")
    print(f"  objd_by_guid entries: {len(idx.objd_by_guid):,}")
    print(f"  by_group_type entries: {len(idx.by_group_type):,}")
    print(f"  cache size: {cache_path.stat().st_size:,} bytes")
