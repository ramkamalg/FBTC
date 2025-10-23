# FBTC - Firmware Flashing Tool

A Python-based firmware flashing tool for embedded devices via Serial/USB communication.

## Features

- 🔌 Flash firmware to microcontrollers and embedded devices
- 📊 Real-time progress tracking with visual progress bar
- ✅ Firmware verification with checksum validation
- 🔄 Automatic bootloader mode entry
- 🔍 Serial port detection and listing
- 📦 Chunked data transfer for reliability
- 🛡️ Error handling and recovery

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### List Available Serial Ports

```bash
python flasher.py --list-ports
```

### Flash Firmware

```bash
# Basic flashing
python flasher.py -p /dev/ttyUSB0 -f firmware.bin

# Flash with custom baudrate
python flasher.py -p COM3 -b 9600 -f firmware.hex

# Flash with verification
python flasher.py -p /dev/ttyUSB0 -f firmware.bin --verify

# Skip bootloader entry (if device is already in bootloader mode)
python flasher.py -p /dev/ttyUSB0 -f firmware.bin --no-bootloader
```

## Command Line Options

- `-p, --port`: Serial port (e.g., `/dev/ttyUSB0`, `COM3`)
- `-b, --baudrate`: Communication baudrate (default: 115200)
- `-f, --firmware`: Path to firmware file (.bin, .hex)
- `--verify`: Verify firmware after flashing
- `--list-ports`: List all available serial ports
- `--no-bootloader`: Skip bootloader entry

## Protocol

The tool uses a simple text-based protocol for communication with the device:

1. **Enter Bootloader**: Sends `BOOTLOADER\n`, expects `READY` or `OK`
2. **Flash Start**: Sends `FLASH_START\n`
3. **Size**: Sends `SIZE:<bytes>\n`
4. **Data Transfer**: Sends firmware in chunks, expects `\x06` (ACK) after each chunk
5. **Flash End**: Sends `FLASH_END\n`
6. **Verify**: Sends `VERIFY\n`, expects MD5 checksum
7. **Reset**: Sends `RESET\n`

## Customization

### Adapting for Your Device

The `FirmwareFlasher` class can be customized for your specific device:

1. **Bootloader Entry**: Modify `enter_bootloader_mode()` method
2. **Flash Protocol**: Adjust commands in `flash_firmware()` method
3. **Chunk Size**: Change `chunk_size` parameter (default: 256 bytes)
4. **Verification**: Customize `verify_firmware()` for your checksum method

### Example: Custom Protocol

```python
from flasher import FirmwareFlasher

class CustomFlasher(FirmwareFlasher):
    def enter_bootloader_mode(self):
        # Your custom bootloader entry sequence
        self.connection.setDTR(False)
        time.sleep(0.1)
        self.connection.setDTR(True)
        return True
```

## Supported File Formats

- `.bin` - Raw binary files
- `.hex` - Intel HEX files
- Any binary firmware format

## Troubleshooting

### Connection Issues
- Ensure correct port and baudrate
- Check device permissions (`sudo chmod 666 /dev/ttyUSB0` on Linux)
- Verify device is powered on

### Flash Failures
- Try lower baudrate (`-b 9600`)
- Reduce chunk size in code
- Use `--no-bootloader` if device is already in bootloader mode

### Permission Denied (Linux)
```bash
sudo usermod -a -G dialout $USER
# Log out and log back in
```

## Development

### Project Structure

```
FBTC/
├── flasher.py          # Main flashing tool
├── requirements.txt    # Python dependencies
└── README.md          # Documentation
```

## License

MIT

## Contributing

Contributions welcome! Please open an issue or PR.
