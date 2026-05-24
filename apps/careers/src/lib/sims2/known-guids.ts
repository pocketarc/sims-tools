/**
 * Hand-curated GUID reference tables. The vehicle list is small and stable
 * enough to live in code (single source of truth: CAREERS.md). Outfits and
 * adult-career GUIDs are produced at build time by scripts/bundle-sims2-data.ts
 * because they're long lists derived from the extracted EA careers.
 */

import type { HexOption } from "@/components/HexCombobox";

/* Carpool vehicles used across EA careers. Frequencies from CAREERS.md
   "Reference: known vehicle GUIDs" table. Sorted by usage descending. */
export const VEHICLE_GUIDS: readonly HexOption[] = [
    { value: "0x0C85AE14", label: "Standard sedan", note: "entry-level default · 184 uses" },
    { value: "0x8C5A4D9E", label: "Mid sedan", note: "mid-career · 79 uses" },
    { value: "0x4CA1487C", label: "Upgraded sedan", note: "40 uses" },
    { value: "0xCC69FDA3", label: "Luxury sedan", note: "senior levels · 16 uses" },
    { value: "0x6CA4110A", label: "Executive sedan", note: "16 uses" },
    { value: "0x6C6CDEC6", label: "Limo", note: "top-of-career · 13 uses" },
    { value: "0xCD08624E", label: "Police cruiser", note: "Law Enforcement L3 · 8 uses" },
    { value: "0xEC860630", label: "Slacker / blue-collar vehicle", note: "8 uses" },
    { value: "0x4C413B80", label: "Military jeep", note: "Military L2 · 7 uses" },
    { value: "0x0CA42373", label: "Sports car", note: "Athletic L4 · 4 uses" },
    { value: "0x0D099B93", label: "Business limo", note: "Business L10 · 4 uses" },
    { value: "0x4D09B954", label: "Medical vehicle", note: "Medicine L1 · 3 uses" },
    { value: "0x4C03451A", label: "Pet career vehicle", note: "Pets Security L2 · 3 uses" },
    { value: "0xAD0AB49C", label: "Top law enforcement vehicle", note: "Law Enforcement L10 · 2 uses" },
    { value: "0xAC43E058", label: "Top military vehicle", note: "Military L10 · 1 use" },
] as const;
