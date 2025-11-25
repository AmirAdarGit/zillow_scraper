# config.py
"""
Configuration file for Nimble API credentials and settings
"""

# Nimble API credentials - Using Base64 token directly
NIMBLE_BASE64_TOKEN = "YWNjb3VudC1zY3JhcGluZ19lbmdpbmVlcl9ob21lX3Rlc3QtcGlwZWxpbmUtemlsbG93X3BpcGVsaW5lOnJPMTEzbm44MDhCbg=="
# ☝️ REPLACE THIS with the FULL Base64 token from your dashboard

NIMBLE_API_URL = "https://api.webit.live/api/v1/realtime/web"

# Zillow search criteria
ZIP_CODE = "61761"
MIN_PRICE = 1000
MAX_PRICE = 2000
PROPERTY_TYPE = "single_family"

# Output settings
OUTPUT_DIR = "output"
OUTPUT_FORMAT = "csv"
