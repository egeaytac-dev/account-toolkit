# Random Mail & User Generator

A desktop application for generating Gmail dot variants and random user data for testing.

![App Screenshot](screenshot.png)

## Features

### 📧 Mail Dot Generator
Gmail ignores dots in email addresses, allowing multiple variants of the same address.  
Example: `john.doe@gmail.com` = `johndoe@gmail.com` = `j.o.h.n.d.o.e@gmail.com`

- Add Gmail addresses (max 16 chars before @)
- Auto-generate & cache all dot variants
- Navigate variants: Prev / Next / Random / Jump to index
- Mark variants as Used with timestamp
- Multi-select with Shift/Ctrl + Click
- Batch toggle Used state for selected variants
- Copy current variant to clipboard
- Delete single or multiple emails
- Variants are cached in JSON for instant loading

### 👤 Random User Generator
Generate realistic fake user data using the [randomuser.me](https://randomuser.me) API.

- Generate users from 20+ countries
- Get name, surname, full name, address, phone
- Filter by curated or all supported countries
- Save generated users to local storage
- Mark saved users as Used
- Multi-select with Shift/Ctrl + Click
- Batch toggle Used / Delete for selected users
- Copy individual fields or full row
- Double-click to load saved user into fields

### 🔐 Password Generator
- Configurable length (8-64 chars)
- Toggle uppercase, lowercase, digits, special chars
- Cryptographically secure generation
- Settings are saved automatically

## Installation

### From Release (Recommended)
1. Download the latest release ZIP from [Releases](../../releases)
2. Extract the ZIP file
3. Run `RandomMailGenerator.exe`

### From Source
```bash
# Clone the repository
git clone https://github.com/egeaytac-dev/random-mail-generator.git
cd random-mail-generator

# Install dependencies
pip install PySide6

# Run the application
python app_pyside.py
```

## Build from Source

```bash
pip install pyinstaller
pyinstaller --onedir --windowed --icon "icon.ico" --name "RandomMailGenerator" app_pyside.py
```

## Requirements
- Python 3.10+
- PySide6

## License

CC BY-NC 4.0 - Personal use only, no commercial use.

## Author

Created by **fleur** ([egeaytac-dev](https://github.com/egeaytac-dev))
