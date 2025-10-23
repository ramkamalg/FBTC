#!/usr/bin/env python3
"""
Firmware Flashing Tool
Supports flashing firmware to embedded devices via Serial/USB
"""

import sys
import time
import argparse
from pathlib import Path
from typing import Optional
import serial
from serial.tools import list_ports


class FirmwareFlasher:
    """Main class for flashing firmware to devices"""
    
    def __init__(self, port: str, baudrate: int = 115200, timeout: int = 5):
        """
        Initialize the flasher
        
        Args:
            port: Serial port (e.g., /dev/ttyUSB0 or COM3)
            baudrate: Communication speed
            timeout: Timeout in seconds
        """
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.connection: Optional[serial.Serial] = None
        
    def connect(self) -> bool:
        """Establish connection to the device"""
        try:
            self.connection = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=self.timeout,
                write_timeout=self.timeout
            )
            print(f"✓ Connected to {self.port} at {self.baudrate} baud")
            return True
        except serial.SerialException as e:
            print(f"✗ Connection failed: {e}")
            return False
    
    def disconnect(self):
        """Close the connection"""
        if self.connection and self.connection.is_open:
            self.connection.close()
            print("✓ Disconnected")
    
    def enter_bootloader_mode(self) -> bool:
        """Send command to enter bootloader mode"""
        print("Entering bootloader mode...")
        try:
            # Send bootloader entry sequence (device-specific)
            self.connection.write(b"BOOTLOADER\n")
            time.sleep(0.5)
            response = self.connection.read(100)
            
            if b"READY" in response or b"OK" in response:
                print("✓ Device in bootloader mode")
                return True
            else:
                print("✗ Failed to enter bootloader mode")
                return False
        except Exception as e:
            print(f"✗ Error: {e}")
            return False
    
    def flash_firmware(self, firmware_path: Path, chunk_size: int = 256) -> bool:
        """
        Flash firmware to the device
        
        Args:
            firmware_path: Path to firmware file (.bin, .hex)
            chunk_size: Size of data chunks to send
        """
        if not firmware_path.exists():
            print(f"✗ Firmware file not found: {firmware_path}")
            return False
        
        # Read firmware file
        firmware_data = firmware_path.read_bytes()
        total_size = len(firmware_data)
        print(f"Firmware size: {total_size} bytes")
        
        # Start flashing
        print("Starting flash process...")
        try:
            # Send flash start command
            self.connection.write(b"FLASH_START\n")
            time.sleep(0.2)
            
            # Send firmware size
            size_cmd = f"SIZE:{total_size}\n".encode()
            self.connection.write(size_cmd)
            time.sleep(0.2)
            
            # Send firmware in chunks
            bytes_sent = 0
            for i in range(0, total_size, chunk_size):
                chunk = firmware_data[i:i + chunk_size]
                self.connection.write(chunk)
                bytes_sent += len(chunk)
                
                # Progress bar
                progress = (bytes_sent / total_size) * 100
                bar_length = 40
                filled = int(bar_length * bytes_sent / total_size)
                bar = '█' * filled + '-' * (bar_length - filled)
                print(f"\r[{bar}] {progress:.1f}% ({bytes_sent}/{total_size} bytes)", end='')
                
                # Wait for acknowledgment
                ack = self.connection.read(1)
                if ack != b'\x06':  # ACK byte
                    print(f"\n✗ Flash failed at byte {bytes_sent}")
                    return False
            
            print("\n✓ Firmware flashed successfully")
            
            # Send flash complete command
            self.connection.write(b"FLASH_END\n")
            time.sleep(0.5)
            
            return True
            
        except Exception as e:
            print(f"\n✗ Flash error: {e}")
            return False
    
    def verify_firmware(self, firmware_path: Path) -> bool:
        """Verify flashed firmware matches the file"""
        print("Verifying firmware...")
        try:
            # Send verify command
            self.connection.write(b"VERIFY\n")
            time.sleep(0.5)
            
            # Read checksum from device
            device_checksum = self.connection.read(32).strip()
            
            # Calculate local checksum
            import hashlib
            local_checksum = hashlib.md5(firmware_path.read_bytes()).hexdigest().encode()
            
            if device_checksum == local_checksum:
                print("✓ Verification successful")
                return True
            else:
                print("✗ Verification failed - checksum mismatch")
                return False
                
        except Exception as e:
            print(f"✗ Verification error: {e}")
            return False
    
    def reset_device(self):
        """Reset the device to run new firmware"""
        print("Resetting device...")
        try:
            self.connection.write(b"RESET\n")
            time.sleep(1)
            print("✓ Device reset")
        except Exception as e:
            print(f"✗ Reset error: {e}")


def list_available_ports():
    """List all available serial ports"""
    ports = list_ports.comports()
    if not ports:
        print("No serial ports found")
        return
    
    print("\nAvailable serial ports:")
    for port in ports:
        print(f"  {port.device} - {port.description}")


def main():
    parser = argparse.ArgumentParser(
        description="Firmware Flashing Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  List available ports:
    python flasher.py --list-ports
  
  Flash firmware:
    python flasher.py -p /dev/ttyUSB0 -f firmware.bin
  
  Flash with verification:
    python flasher.py -p COM3 -f firmware.hex --verify
        """
    )
    
    parser.add_argument('-p', '--port', help='Serial port (e.g., /dev/ttyUSB0, COM3)')
    parser.add_argument('-b', '--baudrate', type=int, default=115200, 
                       help='Baudrate (default: 115200)')
    parser.add_argument('-f', '--firmware', help='Firmware file to flash')
    parser.add_argument('--verify', action='store_true', 
                       help='Verify firmware after flashing')
    parser.add_argument('--list-ports', action='store_true',
                       help='List available serial ports')
    parser.add_argument('--no-bootloader', action='store_true',
                       help='Skip bootloader entry (device already in bootloader)')
    
    args = parser.parse_args()
    
    # List ports mode
    if args.list_ports:
        list_available_ports()
        return 0
    
    # Validate arguments
    if not args.port or not args.firmware:
        parser.print_help()
        return 1
    
    firmware_path = Path(args.firmware)
    
    # Create flasher instance
    flasher = FirmwareFlasher(args.port, args.baudrate)
    
    try:
        # Connect to device
        if not flasher.connect():
            return 1
        
        # Enter bootloader mode
        if not args.no_bootloader:
            if not flasher.enter_bootloader_mode():
                print("Try using --no-bootloader if device is already in bootloader mode")
                return 1
        
        # Flash firmware
        if not flasher.flash_firmware(firmware_path):
            return 1
        
        # Verify if requested
        if args.verify:
            if not flasher.verify_firmware(firmware_path):
                return 1
        
        # Reset device
        flasher.reset_device()
        
        print("\n✓ Flash process completed successfully!")
        return 0
        
    except KeyboardInterrupt:
        print("\n\n✗ Interrupted by user")
        return 1
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        return 1
    finally:
        flasher.disconnect()


if __name__ == "__main__":
    sys.exit(main())
