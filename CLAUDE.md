# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a data collection system designed to scrape competitor shop data from Xiaohongshu (小红书) using mobile automation. The system combines Appium automation framework with computer vision and OCR technologies to collect shop information, product data, and sales metrics.

**Current Status**: Core components implemented - Appium Controller, Vision Module, OCR Module, configuration system, and error handling are complete.

## Architecture

The system follows a modular architecture with 8 core components:

1. **Scheduler** - Manages scheduled tasks and batch execution
2. **Task Manager** - Coordinates collection tasks
3. **Data Collection Engine** - Core collection logic
4. **Appium Controller** - Handles device operations and navigation  
5. **Vision Module** - Image recognition and page state detection
6. **OCR Module** - Text data extraction
5. **Data Processor** - Data cleaning and structuring
6. **Data Storage** - Persistent storage and historical data management

## Key Data Models

- **ShopData**: Store basic shop information (followers, likes, notes count)
- **ProductData**: Product information (price, sales, comments)  
- **ContentData**: Content metrics (title, engagement data, video views)

## Technology Stack

- **Platform**: macOS 10.15+, Android 8.0+
- **Language**: Python 3.8+
- **Automation**: Appium + Android SDK API Level 28+
- **Vision**: OpenCV for image processing
- **OCR**: Tesseract for text extraction
- **Storage**: SQLAlchemy with SQLite
- **Scheduling**: Python schedule library

## Anti-Detection Strategy

The system includes comprehensive anti-detection mechanisms:
- Behavior simulation (random delays 2-8s, realistic scroll patterns)
- Device fingerprint rotation
- Network environment simulation  
- Automatic handling of captchas and rate limiting

## Configuration

Uses YAML configuration file with sections for:
- Device settings (Android emulator/device)
- OCR engine parameters
- Collection timing and retry logic
- Database and logging configuration

## Development Guidelines

When implementing this system:

1. **Security First**: This is a data scraping system - ensure all operations comply with platform terms and implement robust anti-detection
2. **Modular Design**: Follow the defined component architecture strictly
3. **Error Handling**: Implement comprehensive error recovery for network issues, captchas, and rate limits
4. **Configuration Driven**: Use the YAML config structure for all settings
5. **Logging**: Implement detailed operation logging for debugging and monitoring

## Project Structure Expectations

Current project structure:
```
src/
├── core/                    # TODO: Core logic components
│   ├── scheduler.py         # TODO: Task scheduling
│   ├── task_manager.py      # TODO: Task coordination
│   └── data_collection_engine.py  # TODO: Main collection logic
├── automation/              # ✅ Mobile automation
│   └── appium_controller.py # ✅ Appium device control with anti-detection
├── vision/                  # ✅ Computer vision and OCR
│   ├── vision_module.py     # ✅ Page type detection, element finding
│   └── ocr_module.py        # ✅ Text extraction, metric parsing
├── data/                    # ✅ Data models and storage
│   ├── models.py           # ✅ ShopData, ProductData, ContentData models
│   ├── processor.py        # TODO: Data cleaning and validation
│   └── storage.py          # TODO: Database operations
├── utils/                  # ✅ Utilities and configuration
│   ├── config.py          # ✅ YAML config management
│   ├── error_handler.py   # ✅ Error handling with retry logic
│   ├── exceptions.py      # ✅ Custom exception classes
│   ├── helpers.py         # ✅ Common utility functions
│   └── logger.py          # ✅ Logging configuration
├── tests/                 # TODO: Test files
config/
└── config.yaml           # ✅ Main configuration file
main.py                   # ✅ CLI entry point
```

## Important Notes

- **Legal Compliance**: Ensure data collection complies with platform terms of service
- **Rate Limiting**: Implement conservative rate limiting to avoid detection
- **Data Privacy**: Handle collected data responsibly and securely
- **Testing**: Focus on OCR accuracy, vision detection, and error recovery scenarios