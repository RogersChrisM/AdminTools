#utils.utils
import numpy as np
import os
import shutil
import logging
import subprocess
import sys
from datetime import datetime

def needs_log_transform(value):
    """
    Detect if value should be transformed with -log10. Works with strings and numeric types.

    Returns True if:
    - String contains scientific notation with negative exponent (e.g., 'e-26')
    - Numeric and positive but very small (<1e-3)
    Otherwise returns False.
    """
    try:
        fval = float(value)
    except (ValueError, TypeError):
        s = str(value).lower()
        return 'e-' in s

    if 0 < fval < 1e-3:
        return True
    return False

def transform_value(val):
    val_str = str(val).lower()
    try:
        val_float = float(val)
    except ValueError:
        raise ValueError("Input is not a valid number or numeric string")
    if 'e-' in val_str and val_float > 0:
        return -np.log10(val_float)
    else:
        return val_float

def reset_directory(paths):
    if isinstance(paths, str):
        paths = [paths]
    elif not isinstance(paths, (list, tuple)):
        raise TypeError("Input must be a string or a list/tuple of strings")

    for path in paths:
        expanded_path = os.path.expanduser(path)
        if os.path.exists(expanded_path):
            shutil.rmtree(expanded_path)
        os.makedirs(expanded_path)
        
def get_loggers(debug,logger):
    if logger and not debug:
        log=logger.info
        error=logger.error
    else:
        log=print
        error=print
    return log, error

def setup_logging(debug=False, log_dir='~/logs/', logfile=None):
    log_dir=os.path.expanduser(log_dir)
    os.makedirs(log_dir, exist_ok=True)
    if logfile is None:
        calling_scriptName=os.path.basename(sys.argv[0])
        base, _=os.path.splitext(script_name)
        logfile=f'{base}.log'
    if not debug:
        timestamp=datetime.now().strftime('%Y%m%d_%H%M%S')
        base, ext = os.path.splitext(logfile)
        if not ext:
            ext='.log'
        log_filename = f'{base}_{timestamp}{ext}'
        log_path = os.path.join(log_dir, log_filename)
        logging.basicConfig(filename=log_path, level=logging.INFO, format='%(asctime)s %(levelname)s: %(message)s')
        logger = logging.getLogger(__name__)
        return logger, logger.info, logger.error
    else:
        return None, print, print
        
def verify_signature(script_path=None, targetFile=None, logger=None, debug=None):
    """
    Calls verify_signature.sh on the current script or a specified target file.

    Params:
        script_path (str): Path to the signature verification shell script.
                           Defaults to $ADMIN_TOOLS_BASE/utils/verify_signature.sh.
        targetFile (str): File to verify. Defaults to the calling script.
    """
    log,error=get_loggers(debug, logger)

    if script_path is None:
        base=os.environ.get('ADMIN_TOOLS_BASE')
        if not base:
            log("[WARN] ADMIN_TOOLS_BASE not set; skipping signature verification.")
            return
        script_path=os.path.join(base, 'utils', 'verify_signature.sh')

    script_path = os.path.abspath(script_path)
    if not os.path.exists(script_path):
        log(f"[WARN] Verification script not found: {script_path}; skipping.")
        return

    if targetFile is None:
        # Get the absolute path of the currently running script
        targetFile = os.path.abspath(sys.argv[0])

    log(f"[INFO] Running signature verification on: {targetFile}")
    result = subprocess.run([script_path, targetFile], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    if result.returncode != 0:
        error(f"[ERROR] Signature verification failed:\n{result.stderr.strip()}")
        sys.exit(1)

    log("[INFO] Signature verification passed.")
    
def verify_modules(checkList, debug=None, logger=None):
    unverified_modules=[]
    log, error=get_loggers(debug, logger)
    for name in checkList:
        try:
            module=importlib.import_module(name)
            module_path=os.path.abspath(module.__file__)
            log(f"[INFO] Verifying: {name} ({module_path})")
            verify_signature(targetFile=module_path)
        except Exception as e:
            error(f"[ERROR] unable to verify module: {name}")
            unverified_modules.append((name, str(e)))
    if unverified_modules:
        print("[ERROR] The following modules failed signature verification:")
        for name, err in unverified_modules:
            print(f" - {name}: {err}")
        return False
    else:
        log("[INFO] All modules passed signature verification")
    return True


if __name__=='__main__':
    print("Not for standalone use.")
    exit(1)
    
    
    
# --- Signature ---
# Author: CM Rogers (https://github.com/RogersChrisM/)
# Date: 2026-04-22
# SHA256: 252e1e55e8e9206b8b9f454abfa09ae9444a99606d2105dce5a22fc21f06834f
