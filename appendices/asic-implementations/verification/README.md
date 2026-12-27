# Verification

[KAT/LWC_AEAD_KAT_128_128.txt](KAT/LWC_AEAD_KAT_128_128.txt) is the exact same Git blob (`59c21f0a13209f95567a06e3f9066a38ce223a16`) as the reference Basic branch's KAT file at commit `d49288115ff5f49844abe837b06cb3a687f7ba98`. The 33-by-33 grid of AD and PT lengths (0–32 bytes) gives 1,089 cases. The testbench uses the generated include, not an independent implementation as its reference. All 1,089 calls were matched against both this file and the original VHDL wrapper testbench at preparation time; RTL execution against the official upstream revision is pending.
