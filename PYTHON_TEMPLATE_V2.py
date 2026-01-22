'''
"""
================================================================================
PYTHON PROGRAM TEMPLATE WITH COMPREHENSIVE STRUCTURE GUIDE
================================================================================
This file demonstrates the complete hierarchical structure of a Python program.
It serves as both a template for new projects and an educational reference.

================================================================================
1. MODULE IMPORTS (Organized by Source)
================================================================================
"""
# Standard Library Imports (alphabetical order)
import asyncio
import datetime
import json
import logging
import logging.config
import math
import os
import sys
import unittest
import yaml  # Added for configuration
from collections import defaultdict, namedtuple
from pathlib import Path
from typing import List, Dict, Optional, Union, Any, Callable, Tuple, Generator

# Third-Party Imports (grouped by functionality)
# import numpy as np          # Numerical computing
# import pandas as pd         # Data manipulation
# import requests             # HTTP requests
# import aiohttp              # Async HTTP requests
# import pydantic            # Data validation and settings management
# import pytest              # Testing framework

# Local/Application Imports (relative imports)
# from . import config        # Local module in same package
# from .utils import helpers  # Local utility functions

"""
================================================================================
2. GLOBAL CONSTANTS & CONFIGURATION
================================================================================
- Use UPPER_SNAKE_CASE for true constants
- Place configuration values that don't change during execution here
"""
APP_VERSION = "1.0.0"
MAX_RETRIES = 3
DEFAULT_TIMEOUT = 30.0
SUPPORTED_FORMATS = ['.json', '.csv', '.txt']
CONFIG_FILE_PATH = Path("config.yaml")

# Type Aliases for better code documentation
FilePath = Union[str, Path]
UserDict = Dict[str, Union[str, int, List[str]]]
AsyncResult = Union[asyncio.Task, asyncio.Future]

"""
================================================================================
3. LOGGING CONFIGURATION
================================================================================
Professional logging setup with multiple handlers and formatters.
"""
LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "detailed": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s"
        },
        "simple": {
            "format": "%(levelname)s - %(message)s"
        },
        "json": {
            "format": '{"timestamp": "%(asctime)s", "level": "%(levelname)s", "module": "%(module)s", "message": "%(message)s"}',
            "class": "pythonjsonlogger.jsonlogger.JsonFormatter"
        }
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "level": "INFO",
            "formatter": "simple",
            "stream": "ext://sys.stdout"
        },
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "level": "DEBUG",
            "formatter": "detailed",
            "filename": "app.log",
            "maxBytes": 10485760,  # 10MB
            "backupCount": 5,
            "encoding": "utf-8"
        },
        "error_file": {
            "class": "logging.handlers.RotatingFileHandler",
            "level": "ERROR",
            "formatter": "detailed",
            "filename": "errors.log",
            "maxBytes": 10485760,
            "backupCount": 3
        }
    },
    "loggers": {
        "": {  # Root logger
            "level": "DEBUG",
            "handlers": ["console", "file", "error_file"]
        },
        "myapp.module": {
            "level": "INFO",
            "handlers": ["console"],
            "propagate": False
        }
    }
}

# Initialize logging
try:
    logging.config.dictConfig(LOGGING_CONFIG)
except Exception as e:
    # Fallback to basic config if detailed config fails
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    logging.warning(f"Failed to load detailed logging config: {e}")

logger = logging.getLogger(__name__)

"""
================================================================================
4. CONFIGURATION MANAGEMENT
================================================================================
Advanced configuration loading and validation using Pydantic-style patterns.
"""

# If pydantic is not available, we create a simple alternative
try:
    from pydantic import BaseSettings, Field, validator
    from pydantic.error_wrappers import ValidationError as PydanticValidationError
    
    class Settings(BaseSettings):
        """
        Application settings with validation.
        
        Environment variables take precedence over config file values.
        Field validation ensures type safety and constraints.
        """
        app_name: str = Field(default="MyPythonApp", description="Application name")
        debug: bool = Field(default=False, description="Debug mode flag")
        database_url: str = Field(..., description="Database connection URL")
        api_timeout: int = Field(default=30, gt=0, description="API timeout in seconds")
        max_workers: int = Field(default=4, ge=1, le=16, description="Maximum worker threads")
        allowed_hosts: List[str] = Field(default=["localhost", "127.0.0.1"])
        log_level: str = Field(default="INFO", regex="^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$")
        
        @validator('database_url')
        def validate_db_url(cls, v):
            if not v.startswith(('postgresql://', 'mysql://', 'sqlite://')):
                raise ValueError('Invalid database URL format')
            return v
        
        class Config:
            env_file = ".env"
            env_file_encoding = "utf-8"
            case_sensitive = False
    
    HAS_PYDANTIC = True
except ImportError:
    # Fallback implementation without pydantic
    HAS_PYDANTIC = False
    
    class Settings:
        """Simple settings class for when pydantic is not available."""
        
        def __init__(self, **kwargs):
            self.app_name = kwargs.get('app_name', 'MyPythonApp')
            self.debug = kwargs.get('debug', False)
            self.database_url = kwargs.get('database_url', '')
            self.api_timeout = kwargs.get('api_timeout', 30)
            self.max_workers = kwargs.get('max_workers', 4)
            self.allowed_hosts = kwargs.get('allowed_hosts', ['localhost', '127.0.0.1'])
            self.log_level = kwargs.get('log_level', 'INFO')
            
            # Basic validation
            if self.api_timeout <= 0:
                raise ValueError("api_timeout must be positive")
            if not 1 <= self.max_workers <= 16:
                raise ValueError("max_workers must be between 1 and 16")
            if self.log_level not in ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']:
                raise ValueError("Invalid log level")


def load_configuration(config_path: FilePath = None) -> Settings:
    """
    Load configuration from multiple sources with precedence:
    1. Environment variables
    2. Config file
    3. Default values
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Settings object with validated configuration
        
    Raises:
        FileNotFoundError: If config file is specified but not found
        ValueError: If configuration validation fails
    """
    config_path = config_path or CONFIG_FILE_PATH
    
    config_data = {}
    
    # Load from YAML file if it exists
    if config_path and config_path.exists():
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                if config_path.suffix in ['.yaml', '.yml']:
                    config_data = yaml.safe_load(f) or {}
                elif config_path.suffix == '.json':
                    config_data = json.load(f)
                else:
                    logger.warning(f"Unsupported config file format: {config_path.suffix}")
        except Exception as e:
            logger.error(f"Failed to load config file {config_path}: {e}")
    
    # Merge with environment variables (simplified example)
    for key, value in os.environ.items():
        if key.startswith('APP_'):
            config_key = key[4:].lower()
            config_data[config_key] = value
    
    try:
        if HAS_PYDANTIC:
            return Settings(**config_data)
        else:
            return Settings(**config_data)
    except Exception as e:
        logger.error(f"Configuration validation failed: {e}")
        raise


# Global settings instance (lazy-loaded)
_app_settings = None

def get_settings() -> Settings:
    """Get or create the global settings instance."""
    global _app_settings
    if _app_settings is None:
        _app_settings = load_configuration()
    return _app_settings


"""
================================================================================
5. FUNCTION DEFINITIONS
================================================================================
Functions should be organized by:
1. Helper/utility functions first
2. Business logic functions next
3. Main execution functions last
"""

# ------------------------------------------------------------------------------
# BASIC FUNCTION STRUCTURE
# ------------------------------------------------------------------------------
def function_name(param1: type, param2: type = default) -> return_type:
    """
    One-line description of function purpose.
    
    Extended description explaining what the function does, 
    any algorithms used, and important details.
    
    Args:
        param1: Description of first parameter
        param2: Description of second parameter (default: value)
        
    Returns:
        Description of return value
        
    Raises:
        TypeError: If parameters are wrong type
        ValueError: If parameters have invalid values
        
    Examples:
        >>> function_name(1, 2)
        3
    """
    # Function body
    result = param1 + param2
    return result


# ------------------------------------------------------------------------------
# HELPER/UTILITY FUNCTIONS
# ------------------------------------------------------------------------------
def validate_input(value: Any, allowed_types: tuple) -> bool:
    """Validate input type and basic constraints."""
    if not isinstance(value, allowed_types):
        raise TypeError(f"Expected {allowed_types}, got {type(value)}")
    return True


def format_timestamp(timestamp: datetime.datetime) -> str:
    """Convert datetime to standardized string format."""
    return timestamp.strftime("%Y-%m-%d %H:%M:%S")


def safe_division(numerator: float, denominator: float) -> Optional[float]:
    """Perform division with safety checks."""
    try:
        return numerator / denominator if denominator != 0 else None
    except ZeroDivisionError:
        return None


def setup_environment() -> Dict[str, str]:
    """
    Set up and validate the runtime environment.
    
    Returns:
        Dictionary with environment information
    """
    env_info = {
        'python_version': sys.version,
        'platform': sys.platform,
        'cwd': os.getcwd(),
        'env': os.environ.get('PYTHON_ENV', 'development')
    }
    
    # Validate critical environment variables
    required_vars = []
    for var in required_vars:
        if var not in os.environ:
            logger.warning(f"Environment variable {var} is not set")
    
    logger.info(f"Environment setup complete: {env_info}")
    return env_info


# ------------------------------------------------------------------------------
# LAMBDA FUNCTIONS (for simple, one-line operations)
# ------------------------------------------------------------------------------
square = lambda x: x ** 2
is_positive = lambda x: x > 0


"""
================================================================================
6. ASYNC SUPPORT
================================================================================
Modern async/await patterns for I/O-bound operations.
"""

async def fetch_url(url: str, session = None) -> Optional[Dict[str, Any]]:
    """
    Asynchronously fetch data from a URL.
    
    Args:
        url: URL to fetch
        session: Optional aiohttp ClientSession for connection reuse
        
    Returns:
        Parsed JSON response or None on failure
        
    Note:
        Requires aiohttp to be installed for actual HTTP requests.
        This is a template showing the pattern.
    """
    logger.info(f"Fetching URL: {url}")
    
    # If aiohttp is available, use it
    try:
        import aiohttp
        HAS_AIOHTTP = True
    except ImportError:
        HAS_AIOHTTP = False
    
    if HAS_AIOHTTP:
        # Real implementation with aiohttp
        session_provided = session is not None
        if not session_provided:
            session = aiohttp.ClientSession()
        
        try:
            async with session.get(url, timeout=10) as response:
                if response.status == 200:
                    data = await response.json()
                    logger.debug(f"Successfully fetched {url}")
                    return data
                else:
                    logger.error(f"Failed to fetch {url}: Status {response.status}")
                    return None
        except asyncio.TimeoutError:
            logger.error(f"Timeout while fetching {url}")
            return None
        except Exception as e:
            logger.error(f"Error fetching {url}: {e}")
            return None
        finally:
            if not session_provided and session:
                await session.close()
    else:
        # Mock implementation for template
        logger.warning("aiohttp not installed, returning mock data")
        await asyncio.sleep(0.1)  # Simulate async delay
        return {"url": url, "status": "mocked", "data": {"example": "value"}}


async def process_multiple_urls(urls: List[str]) -> Dict[str, Any]:
    """
    Process multiple URLs concurrently using asyncio.
    
    Args:
        urls: List of URLs to process
        
    Returns:
        Dictionary with results and statistics
    """
    logger.info(f"Processing {len(urls)} URLs concurrently")
    
    # Create tasks for all URLs
    tasks = [fetch_url(url) for url in urls]
    
    # Run all tasks concurrently and gather results
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # Process results
    successful = []
    failed = []
    
    for url, result in zip(urls, results):
        if isinstance(result, Exception):
            logger.error(f"URL {url} failed with exception: {result}")
            failed.append(url)
        elif result is None:
            logger.warning(f"URL {url} returned no data")
            failed.append(url)
        else:
            successful.append({"url": url, "data": result})
    
    return {
        "total": len(urls),
        "successful": len(successful),
        "failed": len(failed),
        "successful_urls": [s["url"] for s in successful],
        "failed_urls": failed,
        "results": successful
    }


def run_async_main(async_func: Callable, *args, **kwargs) -> Any:
    """
    Helper function to run async code from synchronous context.
    
    Args:
        async_func: Async function to execute
        *args, **kwargs: Arguments to pass to async_func
        
    Returns:
        Result of the async function
    """
    try:
        # Get or create event loop
        try:
            loop = asyncio.get_running_loop()
            # If we're already in an async context, we need to handle differently
            logger.warning("Async function called from within running event loop")
            # Create a new event loop for this operation
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(async_func(*args, **kwargs))
            loop.close()
            return result
        except RuntimeError:
            # No running event loop
            loop = asyncio.get_event_loop()
            if loop.is_closed():
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
            return loop.run_until_complete(async_func(*args, **kwargs))
    except Exception as e:
        logger.error(f"Failed to run async function: {e}")
        raise


"""
================================================================================
7. CLASS DEFINITIONS
================================================================================
Classes should be organized from most general to most specific.
"""

# ------------------------------------------------------------------------------
# BASE/ABSTRACT CLASSES
# ------------------------------------------------------------------------------
from abc import ABC, abstractmethod


class DataProcessor(ABC):
    """
    Abstract base class for data processors.
    
    This defines the interface that all data processors must implement.
    """
    
    # Class attribute (shared by all instances)
    processor_type: str = "generic"
    
    def __init__(self, source: FilePath):
        """
        Initialize the data processor.
        
        Args:
            source: Path to data source
        """
        self.source = Path(source)
        self._data = None  # Private attribute convention
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    @abstractmethod
    def load_data(self) -> Any:
        """Load data from source. Must be implemented by subclasses."""
        pass
    
    @abstractmethod
    def process(self) -> Any:
        """Process the loaded data. Must be implemented by subclasses."""
        pass
    
    def validate(self) -> bool:
        """Validate the data (can be overridden by subclasses)."""
        return self._data is not None
    
    @classmethod
    def get_processor_info(cls) -> Dict[str, str]:
        """Get information about this processor type."""
        return {
            "type": cls.processor_type,
            "class": cls.__name__
        }
    
    @staticmethod
    def format_result(result: Any) -> str:
        """Static method to format any result."""
        return f"Result: {result}"
    
    def __str__(self) -> str:
        """String representation for users."""
        return f"{self.__class__.__name__}(source={self.source})"
    
    def __repr__(self) -> str:
        """Detailed representation for developers."""
        return f"{self.__class__.__name__}({repr(self.source)})"


# ------------------------------------------------------------------------------
# CONCRETE CLASS IMPLEMENTATIONS
# ------------------------------------------------------------------------------
class JSONProcessor(DataProcessor):
    """Concrete processor for JSON data."""
    
    processor_type = "json"
    
    def __init__(self, source: FilePath, encoding: str = "utf-8"):
        super().__init__(source)
        self.encoding = encoding
    
    def load_data(self) -> Dict[str, Any]:
        """Load JSON data from file."""
        try:
            self.logger.info(f"Loading JSON from {self.source}")
            with open(self.source, 'r', encoding=self.encoding) as f:
                self._data = json.load(f)
            self.logger.info(f"Successfully loaded {len(str(self._data))} bytes of JSON")
            return self._data
        except (FileNotFoundError, json.JSONDecodeError) as e:
            self.logger.error(f"Failed to load JSON from {self.source}: {e}")
            raise ValueError(f"Failed to load JSON: {e}")
    
    def process(self) -> List[Dict[str, Any]]:
        """Process JSON data - example transformation."""
        if self._data is None:
            self.load_data()
        
        # Example processing: extract and transform data
        processed = []
        if isinstance(self._data, dict):
            for key, value in self._data.items():
                processed.append({
                    "key": key,
                    "value": value,
                    "length": len(str(value))
                })
        return processed
    
    def validate(self) -> bool:
        """Extended validation for JSON data."""
        if not super().validate():
            return False
        return isinstance(self._data, (dict, list))


class CSVProcessor(JSONProcessor):
    """Processor for CSV data (inherits from JSONProcessor for example)."""
    
    processor_type = "csv"
    
    def load_data(self) -> List[Dict[str, str]]:
        """Override to load CSV instead of JSON."""
        self.logger.info(f"Loading CSV from {self.source}")
        # In reality, you'd use csv module here
        # This is just an example
        self._data = [{"row": "data"}]
        return self._data


# ------------------------------------------------------------------------------
# ASYNC CLASSES
# ------------------------------------------------------------------------------
class AsyncDataFetcher:
    """
    Asynchronous data fetcher for concurrent operations.
    
    Demonstrates async class methods and proper resource management.
    """
    
    def __init__(self, base_url: str, max_concurrent: int = 5):
        self.base_url = base_url.rstrip('/')
        self.max_concurrent = max_concurrent
        self.session = None
        self.logger = logging.getLogger(f"{__name__}.AsyncDataFetcher")
    
    async def __aenter__(self):
        """Async context manager entry."""
        try:
            import aiohttp
            self.session = aiohttp.ClientSession()
        except ImportError:
            self.logger.warning("aiohttp not available, using mock session")
            self.session = None
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.session:
            await self.session.close()
    
    async def fetch_endpoint(self, endpoint: str) -> Optional[Dict[str, Any]]:
        """Fetch data from a specific endpoint."""
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        return await fetch_url(url, self.session)
    
    async def fetch_multiple(self, endpoints: List[str]) -> List[Optional[Dict[str, Any]]]:
        """Fetch multiple endpoints with concurrency control."""
        semaphore = asyncio.Semaphore(self.max_concurrent)
        
        async def fetch_with_semaphore(endpoint: str):
            async with semaphore:
                return await self.fetch_endpoint(endpoint)
        
        tasks = [fetch_with_semaphore(endpoint) for endpoint in endpoints]
        return await asyncio.gather(*tasks)


# ------------------------------------------------------------------------------
# DATA CLASSES (Python 3.7+)
# ------------------------------------------------------------------------------
from dataclasses import dataclass, field, asdict


@dataclass
class User:
    """
    Data class for user information.
    
    Data classes automatically generate __init__, __repr__, __eq__, etc.
    """
    username: str
    email: str
    age: int = 0
    roles: List[str] = field(default_factory=list)
    is_active: bool = True
    
    def has_permission(self, permission: str) -> bool:
        """Check if user has specific permission."""
        return permission in self.roles
    
    @property
    def display_name(self) -> str:
        """Property: formatted display name."""
        return f"{self.username} ({self.email})"
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'User':
        """Alternative constructor from dictionary."""
        return cls(
            username=data.get('username', ''),
            email=data.get('email', ''),
            age=data.get('age', 0)
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


"""
================================================================================
8. DECORATORS
================================================================================
Custom decorators for cross-cutting concerns.
"""

def log_execution(func):
    """
    Decorator to log function execution.
    
    Example of a simple function decorator.
    """
    def wrapper(*args, **kwargs):
        logger.info(f"Executing {func.__name__}")
        try:
            result = func(*args, **kwargs)
            logger.info(f"Completed {func.__name__} successfully")
            return result
        except Exception as e:
            logger.error(f"Failed {func.__name__}: {e}")
            raise
    return wrapper


def retry(max_attempts: int = 3, delay: float = 1.0):
    """
    Decorator with parameters for retrying failed operations.
    
    Example of a decorator factory.
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_attempts - 1:
                        logger.error(f"Final attempt failed for {func.__name__}: {e}")
                        raise
                    logger.warning(f"Attempt {attempt + 1}/{max_attempts} failed for {func.__name__}: {e}. Retrying...")
                    import time
                    time.sleep(delay)
            return None
        return wrapper
    return decorator


class Timer:
    """
    Context manager for timing code blocks.
    
    Example of a class-based context manager.
    """
    def __enter__(self):
        self.start = datetime.datetime.now()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.end = datetime.datetime.now()
        self.duration = self.end - self.start
        logger.info(f"Execution time: {self.duration.total_seconds():.3f} seconds")


"""
================================================================================
9. GENERATORS & ITERATORS
================================================================================
For memory-efficient data processing.
"""

def read_large_file(file_path: FilePath, chunk_size: int = 1024):
    """
    Generator function to read large files in chunks.
    
    Yields data one chunk at a time to avoid memory issues.
    """
    with open(file_path, 'r', encoding='utf-8') as file:
        while True:
            chunk = file.read(chunk_size)
            if not chunk:
                break
            yield chunk


def fibonacci_sequence(limit: int):
    """
    Generate Fibonacci numbers up to a limit.
    
    Example of mathematical generator.
    """
    a, b = 0, 1
    while a <= limit:
        yield a
        a, b = b, a + b


"""
================================================================================
10. EXCEPTION HANDLING
================================================================================
Custom exceptions for better error handling.
"""

class ProcessingError(Exception):
    """Base exception for processing-related errors."""
    pass


class ValidationError(ProcessingError):
    """Raised when data validation fails."""
    def __init__(self, message: str, field: str = None):
        self.message = message
        self.field = field
        super().__init__(self.message)


class FileFormatError(ProcessingError):
    """Raised for unsupported file formats."""
    pass


class ConfigurationError(Exception):
    """Raised when configuration is invalid or missing."""
    pass


"""
================================================================================
11. MAIN EXECUTION BLOCK
================================================================================
This section contains the code that runs when the script is executed directly.
It should be minimal - just parse arguments and call the main function.
"""

@log_execution
def main():
    """
    Main entry point for the application.
    
    This function orchestrates the entire program flow.
    """
    print("=" * 60)
    print("PYTHON PROGRAM TEMPLATE")
    print("=" * 60)
    
    # Setup
    env_info = setup_environment()
    logger.info(f"Starting application in {env_info['env']} environment")
    
    # Load configuration
    try:
        settings = get_settings()
        logger.info(f"Loaded configuration for {settings.app_name}")
    except Exception as e:
        logger.error(f"Failed to load configuration: {e}")
        return 1
    
    # Example usage of various components
    try:
        # Demonstrate class usage
        user = User("john_doe", "john@example.com", age=30)
        logger.info(f"Created user: {user.display_name}")
        
        # Demonstrate function usage
        result = safe_division(10, 2)
        logger.info(f"Safe division result: {result}")
        
        # Demonstrate generator usage
        logger.info("Fibonacci numbers up to 20:")
        fib_nums = list(fibonacci_sequence(20))
        logger.info(f"Generated {len(fib_nums)} Fibonacci numbers")
        
        # Demonstrate context manager
        with Timer():
            # Simulate some work
            import time
            time.sleep(0.5)
        
        # Demonstrate async functionality (if not in asyncio event loop)
        try:
            asyncio.get_running_loop()
            logger.info("Running in async context, skipping async demo")
        except RuntimeError:
            # We can run async code
            logger.info("Demonstrating async functionality")
            urls = ["https://api.example.com/data1", "https://api.example.com/data2"]
            results = run_async_main(process_multiple_urls, urls[:2])  # Just 2 for demo
            logger.info(f"Async fetch results: {results['successful']}/{results['total']} successful")
        
    except Exception as e:
        logger.error(f"Error occurred: {e}", exc_info=True)
        return 1
    
    logger.info("Program completed successfully!")
    return 0


"""
================================================================================
12. TESTING INTEGRATION
================================================================================
Unit tests and integration tests for the module.
"""

# Test classes should ideally be in separate test files
# but included here for demonstration purposes

class TestBasicFunctions(unittest.TestCase):
    """Test basic utility functions."""
    
    def test_safe_division(self):
        """Test safe_division function."""
        self.assertEqual(safe_division(10, 2), 5)
        self.assertIsNone(safe_division(10, 0))
        self.assertEqual(safe_division(0, 5), 0)
    
    def test_validate_input(self):
        """Test validate_input function."""
        self.assertTrue(validate_input(5, (int, float)))
        with self.assertRaises(TypeError):
            validate_input("string", (int, float))
    
    def test_function_name(self):
        """Test the basic function_name function."""
        self.assertEqual(function_name(1, 2), 3)
        self.assertEqual(function_name(-1, 1), 0)


class TestDataClasses(unittest.TestCase):
    """Test data class functionality."""
    
    def test_user_creation(self):
        """Test User data class creation."""
        user = User("test", "test@example.com", age=25)
        self.assertEqual(user.username, "test")
        self.assertEqual(user.email, "test@example.com")
        self.assertEqual(user.age, 25)
        self.assertTrue(user.is_active)
    
    def test_user_permissions(self):
        """Test user permission methods."""
        user = User("admin", "admin@example.com", roles=["admin", "user"])
        self.assertTrue(user.has_permission("admin"))
        self.assertFalse(user.has_permission("superadmin"))


class TestConfiguration(unittest.TestCase):
    """Test configuration loading."""
    
    def test_settings_creation(self):
        """Test that settings can be created."""
        # Test with minimal data
        test_data = {"database_url": "sqlite:///test.db"}
        
        if HAS_PYDANTIC:
            settings = Settings(**test_data)
            self.assertEqual(settings.database_url, "sqlite:///test.db")
            self.assertEqual(settings.app_name, "MyPythonApp")  # Default
        else:
            settings = Settings(**test_data)
            self.assertEqual(settings.database_url, "sqlite:///test.db")
    
    def test_settings_validation(self):
        """Test settings validation."""
        if HAS_PYDANTIC:
            with self.assertRaises(ValueError):
                Settings(database_url="invalid://url", api_timeout=-1)
        else:
            with self.assertRaises(ValueError):
                Settings(database_url="", api_timeout=-1)


# Integration tests (more comprehensive)
class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.test_data = {"key": "value", "nested": {"inner": "data"}}
    
    def test_json_processor_integration(self):
        """Test JSON processor with mock data."""
        import tempfile
        import os
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.test_data, f)
            temp_path = f.name
        
        try:
            # Test processor
            processor = JSONProcessor(temp_path)
            data = processor.load_data()
            self.assertEqual(data, self.test_data)
            self.assertTrue(processor.validate())
            
            processed = processor.process()
            self.assertEqual(len(processed), 2)  # Two keys in test_data
        finally:
            # Cleanup
            os.unlink(temp_path)


# Parameterized tests example (using unittest.subTest)
class TestParameterized(unittest.TestCase):
    """Tests with multiple parameter sets."""
    
    def test_safe_division_parameters(self):
        """Test safe_division with various parameters."""
        test_cases = [
            (10, 2, 5),
            (0, 5, 0),
            (-10, 2, -5),
            (10, -2, -5),
        ]
        
        for numerator, denominator, expected in test_cases:
            with self.subTest(numerator=numerator, denominator=denominator):
                self.assertEqual(safe_division(numerator, denominator), expected)


# Async tests (requires pytest-asyncio for full functionality)
import asyncio

class TestAsyncFunctions(unittest.TestCase):
    """Tests for async functions."""
    
    def test_async_function_sync(self):
        """Test async function using the run_async_main helper."""
        # Mock test - in real tests you'd mock the HTTP requests
        result = run_async_main(fetch_url, "http://example.com")
        self.assertIsNotNone(result)
    
    @unittest.skipUnless(HAS_PYDANTIC, "Pydantic not available")
    def test_async_decorator_pattern(self):
        """Test pattern for async tests."""
        async def async_test():
            return await fetch_url("http://example.com")
        
        # This is simplified - real async tests need proper event loop handling
        result = run_async_main(async_test)
        self.assertIsNotNone(result)


# Test discovery and running
def run_tests():
    """
    Run all tests in the module.
    
    Returns:
        True if all tests pass, False otherwise
    """
    # Discover and run tests
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromModule(sys.modules[__name__])
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


"""
================================================================================
13. MODULE GUARD
================================================================================
This ensures code only runs when the script is executed directly,
not when imported as a module.
"""
if __name__ == "__main__":
    """
    EXECUTION FLOW:
    1. Python interpreter parses the entire file
    2. All definitions (functions, classes, constants) are loaded
    3. The __name__ variable is set to "__main__" if run directly
    4. The main() function is called
    5. Exit code is returned to the operating system
    
    COMMAND LINE USAGE:
    python template.py           # Run main program
    python template.py --test    # Run tests
    python template.py --help    # Show help
    """
    import argparse
    
    parser = argparse.ArgumentParser(description="Python Program Template")
    parser.add_argument('--test', action='store_true', help='Run unit tests')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    parser.add_argument('--config', type=str, help='Path to configuration file')
    
    args = parser.parse_args()
    
    if args.test:
        # Run tests
        logger.info("Running tests...")
        success = run_tests()
        sys.exit(0 if success else 1)
    else:
        # Run main program
        if args.config:
            CONFIG_FILE_PATH = Path(args.config)
        
        if args.verbose:
            # Increase log level for verbose mode
            logging.getLogger().setLevel(logging.DEBUG)
            logger.debug("Verbose mode enabled")
        
        exit_code = main()
        sys.exit(exit_code)


"""
================================================================================
14. BEST PRACTICES SUMMARY
================================================================================

ORGANIZATION:
1. Imports (standard lib, third-party, local)
2. Constants and configuration
3. Logging setup
4. Configuration management
5. Function definitions
6. Class definitions
7. Decorators
8. Generators & iterators
9. Async support
10. Exception handling
11. Main execution logic
12. Testing integration
13. Module guard (if __name__ == "__main__")

CODING STANDARDS:
- Follow PEP 8 style guide
- Use meaningful, descriptive names
- Write docstrings for all public modules, functions, classes, methods
- Keep functions small and focused (Single Responsibility Principle)
- Use type hints for better documentation and IDE support
- Handle exceptions appropriately

PERFORMANCE:
- Use generators for large datasets
- Use async/await for I/O-bound operations
- Avoid global variables when possible
- Use list/dict comprehensions for simple transformations
- Cache expensive computations with functools.lru_cache

TESTING:
- Write unit tests for functions and methods
- Include integration tests for critical paths
- Use unittest or pytest frameworks
- Mock external dependencies in tests
- Aim for high test coverage (>80%)

MAINTENANCE:
- Update docstrings when code changes
- Deprecate rather than immediately remove old functionality
- Use version control (git) with meaningful commit messages
- Document breaking changes in CHANGELOG.md

SECURITY:
- Validate all external inputs
- Use environment variables for secrets
- Implement proper error handling (don't expose stack traces)
- Keep dependencies updated
- Use security linters (bandit, safety)
"""

"""
================================================================================
15. ADDITIONAL NOTES FOR LARGER PROJECTS
================================================================================

PACKAGE STRUCTURE for larger applications:
my_project/
│
├── my_package/
│   ├── __init__.py           # Package initialization
│   ├── module1.py            # Module with related functionality
│   ├── module2.py
│   ├── subpackage/
│   │   ├── __init__.py
│   │   └── helpers.py
│   └── utils/
│       ├── __init__.py
│       ├── validators.py
│       └── async_helpers.py
│
├── tests/                    # Test directory (mirrors package structure)
│   ├── __init__.py
│   ├── unit/
│   │   ├── test_module1.py
│   │   └── test_module2.py
│   ├── integration/
│   │   └── test_integration.py
│   └── fixtures/            # Test data and fixtures
│
├── config/                   # Configuration files
│   ├── development.yaml
│   ├── production.yaml
│   └── test.yaml
│
├── data/                     # Data files (if needed)
├── docs/                     # Documentation
├── requirements/
│   ├── base.txt             # Base dependencies
│   ├── development.txt      # Dev dependencies
│   └── production.txt       # Production dependencies
├── .env.example             # Environment template
├── .gitignore               # Git ignore file
├── README.md                # Project documentation
├── pyproject.toml           # Modern project configuration
├── setup.py                 # Package installation (legacy)
└── main.py                  # Entry point (if applicable)

VIRTUAL ENVIRONMENTS:
- Always use virtual environments for project isolation
- Create with: python -m venv venv
- Activate with: source venv/bin/activate (Linux/Mac) or venv\Scripts\activate (Windows)

DEPENDENCY MANAGEMENT:
- Modern: Use pyproject.toml with [project] or [tool.poetry] section
- Traditional: Use requirements.txt
- Pin versions for production: package==1.2.3
- Use ranges for development: package>=1.2,<2.0

CI/CD PIPELINE:
- Add .github/workflows/ for GitHub Actions
- Include testing, linting, and security scanning
- Configure automatic deployment for tagged releases

MONITORING & OBSERVABILITY:
- Add structured logging (JSON format)
- Include metrics collection (Prometheus)
- Implement health check endpoints
- Add distributed tracing for microservices

CONTAINERIZATION:
- Add Dockerfile for container builds
- Use multi-stage builds for smaller images
- Include docker-compose.yml for local development
- Set non-root user for security

CLOUD DEPLOYMENT:
- Add infrastructure as code (Terraform/CloudFormation)
- Configure auto-scaling and load balancing
- Set up monitoring and alerting
- Implement zero-downtime deployment strategies

API DESIGN (if applicable):
- Use OpenAPI/Swagger for documentation
- Implement versioning (URL or header-based)
- Add rate limiting and throttling
- Include comprehensive error responses

DATABASE MIGRATIONS:
- Use Alembic for SQLAlchemy projects
- Keep migrations idempotent when possible
- Test migrations in staging before production
- Maintain rollback scripts for critical changes

CACHING STRATEGY:
- Implement Redis/Memcached for frequent queries
- Use CDN for static assets
- Add cache invalidation logic
- Monitor cache hit rates

SECURITY BEST PRACTICES:
- Implement authentication/authorization
- Use HTTPS everywhere
- Add CSRF protection for web apps
- Regular security dependency scanning
- Secrets management with Vault or similar
'''