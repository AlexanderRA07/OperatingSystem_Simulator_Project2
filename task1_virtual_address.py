"""
Task #1 - Virtual Address Translator
=====================================
A 32-bit virtual address is split into two parts by the OS:
  - Page Number : identifies WHICH page in the page table
  - Offset      : identifies WHERE within that page

Given a page size in KB, we convert it to bytes, then:
  page_number = virtual_address // page_size_bytes
  offset      = virtual_address %  page_size_bytes

Example: address=10500, page_size=2 KB (2048 bytes)
  page_number = 10500 // 2048 = 5
  offset      = 10500 %  2048 = 260
"""

# ─────────────────────────────────────────────
# Input block: read page size and virtual address
# ─────────────────────────────────────────────
def get_inputs():
    """Prompt the user for page size (KB) and virtual address (decimal)."""
    while True:
        try:
            page_size_kb = int(input("Enter page size (KB): "))
            if page_size_kb <= 0 or (page_size_kb & (page_size_kb - 1)) != 0:
                print("  Page size must be a positive power of 2 (e.g. 1, 2, 4, 8 ...).")
                continue
            break
        except ValueError:
            print("  Please enter a valid integer.")

    while True:
        try:
            virtual_address = int(input("Enter a virtual address: "))
            if virtual_address < 0:
                print("  Virtual address must be non-negative.")
                continue
            # 32-bit address space: 0 to 2^32 - 1
            if virtual_address > 0xFFFFFFFF:
                print("  Virtual address exceeds 32-bit limit (max 4294967295).")
                continue
            break
        except ValueError:
            print("  Please enter a valid integer.")

    return page_size_kb, virtual_address


# ─────────────────────────────────────────────
# Translation block: compute page number and offset
# ─────────────────────────────────────────────
def translate_address(virtual_address, page_size_kb):
    """
    Convert a virtual address to (page_number, offset).

    page_size_bytes = page_size_kb * 1024
    page_number     = virtual_address // page_size_bytes   (integer division)
    offset          = virtual_address %  page_size_bytes   (remainder)
    """
    page_size_bytes = page_size_kb * 1024          # KB → bytes
    page_number     = virtual_address // page_size_bytes
    offset          = virtual_address %  page_size_bytes
    return page_number, offset


# ─────────────────────────────────────────────
# Output block: display results
# ─────────────────────────────────────────────
def display_result(virtual_address, page_number, offset):
    """Print the translated address components."""
    print(f"\nThe address {virtual_address} contains: "
          f"page number= {page_number}  offset= {offset}")


# ─────────────────────────────────────────────
# Main entry point
# ─────────────────────────────────────────────
if __name__ == "__main__":
    page_size_kb, virtual_address = get_inputs()
    page_number, offset = translate_address(virtual_address, page_size_kb)
    display_result(virtual_address, page_number, offset)
