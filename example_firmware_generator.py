#!/usr/bin/env python3
"""
Example firmware file generator for testing the flasher
"""

import random
import struct
from pathlib import Path


def generate_test_firmware(size: int = 1024, output: str = "test_firmware.bin"):
    """
    Generate a test firmware file with random data
    
    Args:
        size: Size in bytes
        output: Output filename
    """
    # Header (16 bytes)
    header = struct.pack(
        ">4sIII",
        b"FBTC",  # Magic number
        1,        # Version
        size,     # Firmware size
        0xDEADBEEF  # Checksum placeholder
    )
    
    # Generate random firmware data
    firmware_data = bytes([random.randint(0, 255) for _ in range(size - 16)])
    
    # Combine
    full_firmware = header + firmware_data
    
    # Write to file
    Path(output).write_bytes(full_firmware)
    print(f"Generated test firmware: {output} ({len(full_firmware)} bytes)")
    
    # Print hex dump of first 64 bytes
    print("\nFirst 64 bytes (hex):")
    for i in range(0, min(64, len(full_firmware)), 16):
        hex_str = " ".join(f"{b:02x}" for b in full_firmware[i:i+16])
        ascii_str = "".join(chr(b) if 32 <= b < 127 else "." for b in full_firmware[i:i+16])
        print(f"{i:04x}: {hex_str:<48} {ascii_str}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Generate test firmware files")
    parser.add_argument("-s", "--size", type=int, default=1024, 
                       help="Firmware size in bytes (default: 1024)")
    parser.add_argument("-o", "--output", default="test_firmware.bin",
                       help="Output filename (default: test_firmware.bin)")
    
    args = parser.parse_args()
    generate_test_firmware(args.size, args.output)
