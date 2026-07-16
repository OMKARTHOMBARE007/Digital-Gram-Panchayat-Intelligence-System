# DGPIS Testing Strategy and Security Architecture

This document outlines the testing strategy, test scripts framework, and security protocols designed to validate the stability, scalability, and integrity of the **Digital Gram Panchayat Intelligence System (DGPIS)**.

---

## 1. Testing Framework and Strategy

The system undergoes testing at three validation layers:

```text
       [Testing Lifecycle]
  ┌───────────────────────────┐
  │  1. Unit Testing          │ ◄── Validates individual Python services and SQL functions
  └─────────────┬─────────────┘
                ▼
  ┌───────────────────────────┐
  │  2. Integration Testing   │ ◄── Asserts API routing, auth session cookies, & Webhook payloads
  └─────────────┬─────────────┘
                ▼
  ┌───────────────────────────┐
  │  3. Security / Load Tests │ ◄── Verifies SQL Injection vulnerability resistance & concurrent page hits
  └───────────────────────────┘
```

---

## 2. Automated Test Script Harness (`test_app.py`)

Below is the automated python testing script structure utilizing python's `unittest` library and Flask test contexts.

### 2.1 File: `tests/test_app.py`
Create a test file to assert backend routing security and prediction fallback layers:
```python
import unittest
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.services.ml_service import predict_complaint_priority

class DGPISTestCase(unittest.TestCase):

    def setUp(self):
        # Configure app for testing
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['DB_TYPE'] = 'sqlite'
        self.app.config['SQLITE_DB_PATH'] = ':memory:' # In-memory database for testing speed
        self.client = self.app.test_client()

    def test_public_homepage(self):
        """Assert that public index loads without requiring login redirects."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Digital Gram Panchayat', response.data)

    def test_anonymous_redirect(self):
        """Assert that accessing protected consoles redirects to login screen."""
        response = self.client.get('/admin/dashboard', follow_redirects=True)
        self.assertIn(b'Please log in to access this page.', response.data)

    def test_priority_classifier_fallback(self):
        """Verify that NLP classifier correctly flags critical keywords as High priority."""
        priority_high = predict_complaint_priority("live electrical wire hanging loose from pole danger")
        self.assertEqual(priority_high, "High")

        priority_low = predict_complaint_priority("minor leaf littering in public park")
        self.assertEqual(priority_low, "Low")

if __name__ == '__main__':
    unittest.main()
```
*Run tests using cmd: `python -m unittest tests/test_app.py`*

---

## 3. Security Architecture and Compliance

### 3.1 Parameterized Queries (SQL Injection Prevention)
To prevent SQL Injection vulnerabilities, DGPIS completely avoids query string concatenation. All database interactions utilize raw parameterized queries via PyMySQL/SQLite execution modules:
```python
# SECURE (DGPIS Implementation)
execute_query("SELECT * FROM users WHERE username = %s", (user_input,))

# INSECURE (Avoided)
execute_query(f"SELECT * FROM users WHERE username = '{user_input}'")
```

### 3.2 Secure Hashing (Password Crypt Analysis)
Password strings are never saved in plain text. DGPIS leverages `werkzeug.security` utilizing the **scrypt** cryptographic key-derivation function:
* **Storage format**: `scrypt:32768:16:1$salt$hash_value`.
* This model is resistant to brute-force and dictionary attacks.
