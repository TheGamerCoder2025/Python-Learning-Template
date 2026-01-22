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
import datetime
import json
import math
import os
import sys
from collections import defaultdict, namedtuple
from pathlib import Path
from typing import List, Dict, Optional, Union, Any

# Third-Party Imports (grouped by functionality)
# import numpy as np          # Numerical computing
# import pandas as pd         # Data manipulation
# import requests             # HTTP requests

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

# Type Aliases for better code documentation
FilePath = Union[str, Path]
UserDict = Dict[str, Union[str, int, List[str]]]

"""
================================================================================
3. FUNCTION DEFINITIONS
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


# ------------------------------------------------------------------------------
# LAMBDA FUNCTIONS (for simple, one-line operations)
# ------------------------------------------------------------------------------
square = lambda x: x ** 2
is_positive = lambda x: x > 0

"""
================================================================================
4. CLASS DEFINITIONS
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
            with open(self.source, 'r', encoding=self.encoding) as f:
                self._data = json.load(f)
            return self._data
        except (FileNotFoundError, json.JSONDecodeError) as e:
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
        # In reality, you'd use csv module here
        # This is just an example
        self._data = [{"row": "data"}]
        return self._data


# ------------------------------------------------------------------------------
# DATA CLASSES (Python 3.7+)
# ------------------------------------------------------------------------------
from dataclasses import dataclass, field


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


"""
================================================================================
5. DECORATORS
================================================================================
Custom decorators for cross-cutting concerns.
"""

def log_execution(func):
    """
    Decorator to log function execution.
    
    Example of a simple function decorator.
    """
    def wrapper(*args, **kwargs):
        print(f"[LOG] Executing {func.__name__}")
        result = func(*args, **kwargs)
        print(f"[LOG] Completed {func.__name__}")
        return result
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
                        raise
                    print(f"Attempt {attempt + 1} failed: {e}. Retrying...")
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
        print(f"Execution time: {self.duration.total_seconds():.3f} seconds")


"""
================================================================================
6. GENERATORS & ITERATORS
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
7. EXCEPTION HANDLING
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


"""
================================================================================
8. MAIN EXECUTION BLOCK
================================================================================
This section contains the code that runs when the script is executed directly.
It should be minimal - just parse arguments and call the main function.
"""

def main():
    """
    Main entry point for the application.
    
    This function orchestrates the entire program flow.
    """
    print("=" * 60)
    print("PYTHON PROGRAM TEMPLATE")
    print("=" * 60)
    
    # Example usage of various components
    try:
        # Demonstrate class usage
        user = User("john_doe", "john@example.com", age=30)
        print(f"Created user: {user.display_name}")
        
        # Demonstrate function usage
        result = safe_division(10, 2)
        print(f"Safe division result: {result}")
        
        # Demonstrate generator usage
        print("Fibonacci numbers up to 20:")
        for num in fibonacci_sequence(20):
            print(num, end=" ")
        print()
        
        # Demonstrate context manager
        with Timer():
            # Simulate some work
            import time
            time.sleep(0.5)
        
    except Exception as e:
        print(f"Error occurred: {e}", file=sys.stderr)
        return 1
    
    print("\nProgram completed successfully!")
    return 0


"""
================================================================================
9. MODULE GUARD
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
    """
    exit_code = main()
    sys.exit(exit_code)


"""
================================================================================
10. BEST PRACTICES SUMMARY
================================================================================

ORGANIZATION:
1. Imports (standard lib, third-party, local)
2. Constants and configuration
3. Function definitions
4. Class definitions
5. Main execution logic
6. Module guard (if __name__ == "__main__")

CODING STANDARDS:
- Follow PEP 8 style guide
- Use meaningful, descriptive names
- Write docstrings for all public modules, functions, classes, methods
- Keep functions small and focused (Single Responsibility Principle)
- Use type hints for better documentation and IDE support
- Handle exceptions appropriately

PERFORMANCE:
- Use generators for large datasets
- Avoid global variables when possible
- Use list/dict comprehensions for simple transformations
- Cache expensive computations with functools.lru_cache

TESTING:
- Write unit tests for functions and methods
- Use if __name__ == "__main__" for example/demo code
- Consider doctests for documentation examples

MAINTENANCE:
- Update docstrings when code changes
- Deprecate rather than immediately remove old functionality
- Use version control (git) with meaningful commit messages
"""

"""
================================================================================
ADDITIONAL NOTES FOR LARGER PROJECTS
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
│       └── validators.py
│
├── tests/                    # Test directory (mirrors package structure)
│   ├── __init__.py
│   ├── test_module1.py
│   └── test_module2.py
│
├── data/                     # Data files (if needed)
├── docs/                     # Documentation
├── requirements.txt          # Dependencies
├── setup.py                  # Package installation
├── .gitignore               # Git ignore file
├── README.md                # Project documentation
└── main.py                  # Entry point (if applicable)

VIRTUAL ENVIRONMENTS:
- Always use virtual environments for project isolation
- Create with: python -m venv venv
- Activate with: source venv/bin/activate (Linux/Mac) or venv\Scripts\activate (Windows)

DEPENDENCY MANAGEMENT:
- Use requirements.txt or pyproject.toml
- Pin versions for production: package==1.2.3
- Use ranges for development: package>=1.2,<2.0
"""
'''