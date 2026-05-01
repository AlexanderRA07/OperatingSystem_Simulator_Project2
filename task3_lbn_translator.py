"""
Task #3 - Logical Block Number (LBN) to Physical Address Translator
====================================================================
A hard disk organises its storage in three physical dimensions:
  Cylinder  (C) – the concentric track ring (0 … cylinders-1)
  Plate     (P) – the disk surface / head number (0 … tracks-1)
  Sector    (S) – the angular slice of a track (0 … sectors-1)

The OS flattens this 3-D geometry into a linear LBN (Logical Block
Number) using the formula:

  LBN = C * (tracks * sectors) + P * sectors + S

To reverse this (given LBN → find C, P, S):

  sectors_per_cylinder = tracks * sectors
  C = LBN // sectors_per_cylinder
  remainder = LBN % sectors_per_cylinder
  P = remainder // sectors
  S = remainder %  sectors

Example:
  LBN=1041, cylinders=1000, tracks=20, sectors=63
  sectors_per_cylinder = 20 * 63 = 1260
  C = 1041 // 1260 = 0
  remainder = 1041 % 1260 = 1041
  P = 1041 // 63 = 16
  S = 1041 %  63 = 33
  → <0, 16, 33>
"""


# ─────────────────────────────────────────────
# Input block: read LBN and disk geometry from user
# ─────────────────────────────────────────────
def read_positive_int(prompt):
    """Read a positive integer from the console with basic validation."""
    while True:
        try:
            val = int(input(prompt))
            if val > 0:
                return val
            print("  Value must be a positive integer (> 0).")
        except ValueError:
            print("  Please enter a valid integer.")


def get_inputs():
    """
    Collect the four required values:
      lbn        – the logical block number to translate
      cylinders  – total number of cylinders on the disk
      tracks     – number of tracks (plates/surfaces) per cylinder
      sectors    – number of sectors per track
    LBN is allowed to be 0 (sector <0,0,0>); geometry values must be ≥ 1.
    """
    while True:
        try:
            lbn = int(input("Enter a logical block number: "))
            if lbn >= 0:
                break
            print("  LBN must be non-negative.")
        except ValueError:
            print("  Please enter a valid integer.")

    cylinders = read_positive_int("Enter HD number of cylinders: ")
    tracks    = read_positive_int("Enter HD number of tracks   : ")
    sectors   = read_positive_int("Enter HD number of sectors  : ")

    # Validate that LBN fits within the disk's total capacity
    total_blocks = cylinders * tracks * sectors
    if lbn >= total_blocks:
        print(f"\n  [Warning] LBN {lbn} exceeds disk capacity "
              f"({total_blocks} blocks total — 0 to {total_blocks - 1}).")
        print("  The result may not correspond to a real physical location.")

    return lbn, cylinders, tracks, sectors


# ─────────────────────────────────────────────
# Translation block: LBN → <Cylinder, Plate, Sector>
# ─────────────────────────────────────────────
def lbn_to_cps(lbn, cylinders, tracks, sectors):
    """
    Convert a linear Logical Block Number to its physical
    <Cylinder, Plate (track), Sector> coordinates.

    sectors_per_cylinder = tracks * sectors
      C         = lbn // sectors_per_cylinder
      remainder = lbn %  sectors_per_cylinder
      P         = remainder // sectors
      S         = remainder %  sectors
    """
    sectors_per_cylinder = tracks * sectors          # total sectors in one cylinder

    cylinder  = lbn // sectors_per_cylinder          # outer dimension (slowest changing)
    remainder = lbn %  sectors_per_cylinder

    plate     = remainder // sectors                 # mid dimension
    sector    = remainder %  sectors                 # inner dimension (fastest changing)

    return cylinder, plate, sector


# ─────────────────────────────────────────────
# Output block: display the physical address
# ─────────────────────────────────────────────
def display_result(lbn, cylinder, plate, sector):
    """Print the LBN alongside its <C, P, S> physical address."""
    print(f"\nThe logical block number {lbn} is located at "
          f"< {cylinder} , {plate} , {sector} >")


# ─────────────────────────────────────────────
# Main entry point
# ─────────────────────────────────────────────
if __name__ == "__main__":
    lbn, cylinders, tracks, sectors = get_inputs()
    cylinder, plate, sector = lbn_to_cps(lbn, cylinders, tracks, sectors)
    display_result(lbn, cylinder, plate, sector)
