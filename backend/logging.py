import os
import sys

# 1. Force python to load the real stdlib logging by popping 'logging' from sys.modules
current_dir = os.path.dirname(os.path.abspath(__file__))

# Remove from sys.modules so the import isn't bypassed
my_module = sys.modules.pop('logging', None)

# Temporarily remove current directory from path
path_removed = False
if sys.path and sys.path[0] == current_dir:
    sys.path.pop(0)
    path_removed = True

# Load standard library logging
import logging as real_logging

# Restore path
if path_removed:
    sys.path.insert(0, current_dir)

# 2. Put real logging back into sys.modules
sys.modules['logging'] = real_logging

# 3. Copy standard logging attributes into current module namespace (to satisfy any active import references)
for attr in dir(real_logging):
    if not attr.startswith('__'):
        globals()[attr] = getattr(real_logging, attr)

# 4. Now define custom structured logging components
import json
from datetime import datetime

class StructuredJSONFormatter(real_logging.Formatter):
    def format(self, record: real_logging.LogRecord) -> str:
        log_record = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        # Include custom extra parameters
        standard_attrs = {
            'args', 'asctime', 'created', 'exc_info', 'exc_text', 'filename',
            'funcName', 'levelname', 'levelno', 'lineno', 'module',
            'msecs', 'message', 'msg', 'name', 'pathname', 'process',
            'processName', 'relativeCreated', 'stack_info', 'thread', 'threadName'
        }
        for key, value in record.__dict__.items():
            if key not in standard_attrs and not key.startswith('_'):
                log_record[key] = value

        if record.exc_info:
            log_record["exception"] = self.formatException(record.exc_info)
            
        return json.dumps(log_record)

def setup_logging():
    try:
        from settings import settings
        log_level_str = settings.LOG_LEVEL
    except Exception:
        log_level_str = "INFO"
        
    log_level = getattr(real_logging, log_level_str.upper(), real_logging.INFO)
    
    # Configure root logger
    root_logger = real_logging.getLogger()
    root_logger.setLevel(log_level)
    
    # Clear existing handlers
    if root_logger.handlers:
        root_logger.handlers.clear()
        
    # Setup custom console handler
    import sys as std_sys
    console_handler = real_logging.StreamHandler(std_sys.stdout)
    console_handler.setFormatter(StructuredJSONFormatter())
    
    root_logger.addHandler(console_handler)
    
    # Disable uvicorn standard formatters
    for logger_name in ["uvicorn", "uvicorn.error", "uvicorn.access"]:
        l = real_logging.getLogger(logger_name)
        l.handlers = []
        l.propagate = True

setup_logging()
logger = real_logging.getLogger("app")
