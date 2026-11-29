"""
OTHRYS Fleet Sentinel - Live vital checks for services.
Monitors health endpoints and privacy compliance.
"""

import unittest
from unittest.mock import patch, MagicMock
import urllib.error
import urllib.request
import json
import time
from datetime import datetime, timezone


class LiveVitalCheck:
    """Base class for live vital checks."""
    
    def __init__(self, name, endpoint, expected_status=200):
        self.name = name
        self.endpoint = endpoint
        self.expected_status = expected_status
        self.last_check = None
        self.last_result = None
    
    def check(self):
        """Perform the vital check. Returns True if healthy."""
        raise NotImplementedError
    
    def record_check(self, result):
        """Record the check result."""
        self.last_check = datetime.now(timezone.utc)
        self.last_result = result
        return result


class PrivacyCheck(LiveVitalCheck):
    """Check privacy/legal compliance for a service."""
    
    def __init__(self, name, privacy_url, expected_status=200):
        super().__init__(name, privacy_url, expected_status)
        self.privacy_url = privacy_url
    
    def check(self):
        """Check if privacy page is accessible."""
        try:
            req = urllib.request.Request(self.privacy_url, method='GET')
            with urllib.request.urlopen(req, timeout=10) as response:
                status = response.status
                result = status == self.expected_status
                return self.record_check(result)
        except urllib.error.HTTPError as e:
            # Log the error but don't fail on 402 (payment required)
            # This indicates the service is behind a payment wall
            # which violates closed-valve compliance
            if e.code == 402:
                return self.record_check(False)
            return self.record_check(False)
        except Exception as e:
            return self.record_check(False)


class HealthCheck(LiveVitalCheck):
    """Check service health endpoint."""
    
    def check(self):
        """Check if health endpoint is accessible."""
        try:
            req = urllib.request.Request(self.endpoint, method='GET')
            with urllib.request.urlopen(req, timeout=10) as response:
                status = response.status
                result = status == self.expected_status
                return self.record_check(result)
        except urllib.error.HTTPError as e:
            return self.record_check(False)
        except Exception as e:
            return self.record_check(False)


class FleetSentinel:
    """Monitor fleet of services for vital signs."""
    
    def __init__(self):
        self.checks = []
        self.results = {}
    
    def add_check(self, check):
        """Add a vital check to monitor."""
        self.checks.append(check)
    
    def run_checks(self):
        """Run all registered checks."""
        self.results = {}
        for check in self.checks:
            result = check.check()
            self.results[check.name] = {
                'healthy': result,
                'last_check': check.last_check,
                'endpoint': check.endpoint
            }
        return self.results
    
    def get_failures(self):
        """Get list of failed checks."""
        failures = []
        for name, data in self.results.items():
            if not data['healthy']:
                failures.append({
                    'name': name,
                    'endpoint': data['endpoint'],
                    'last_check': data['last_check']
                })
        return failures


def check_sql_formatter_privacy():
    """Check SQL Formatter privacy compliance."""
    privacy_url = "https://othrys.be/legal/privacy"
    check = PrivacyCheck("SQL Formatter Privacy", privacy_url)
    return check.check()


def check_sql_formatter_health():
    """Check SQL Formatter health endpoint."""
    health_url = "https://sqlformat.othrys.be/health"
    check = HealthCheck("SQL Formatter Health", health_url)
    return check.check()


def check_dialect_beautifier_privacy():
    """Check Dialect Beautifier privacy compliance."""
    privacy_url = "https://othrys.be/legal/privacy"
    check = PrivacyCheck("Dialect Beautifier Privacy", privacy_url)
    return check.check()


def check_dialect_beautifier_health():
    """Check Dialect Beautifier health endpoint."""
    health_url = "https://dialect.othrys.be/health"
    check = HealthCheck("Dialect Beautifier Health", health_url)
    return check.check()


def run_fleet_sentinel():
    """Run all fleet sentinel checks."""
    sentinel = FleetSentinel()
    
    # Add SQL Formatter checks
    sentinel.add_check(PrivacyCheck("SQL Formatter Privacy", "https://othrys.be/legal/privacy"))
    sentinel.add_check(HealthCheck("SQL Formatter Health", "https://sqlformat.othrys.be/health"))
    
    # Add Dialect Beautifier checks
    sentinel.add_check(PrivacyCheck("Dialect Beautifier Privacy", "https://othrys.be/legal/privacy"))
    sentinel.add_check(HealthCheck("Dialect Beautifier Health", "https://dialect.othrys.be/health"))
    
    results = sentinel.run_checks()
    failures = sentinel.get_failures()
    
    return {
        'results': results,
        'failures': failures,
        'timestamp': datetime.now(timezone.utc).isoformat()
    }


# Test suite
class TestFleetSentinel(unittest.TestCase):
    """Tests for Fleet Sentinel functionality."""
    
    def test_privacy_check_success(self):
        """Test privacy check with successful response."""
        check = PrivacyCheck("Test Service", "https://example.com/privacy")
        
        with patch('urllib.request.urlopen') as mock_urlopen:
            mock_response = MagicMock()
            mock_response.status = 200
            mock_response.__enter__ = MagicMock(return_value=mock_response)
            mock_response.__exit__ = MagicMock(return_value=False)
            mock_urlopen.return_value = mock_response
            
            result = check.check()
            self.assertTrue(result)
    
    def test_privacy_check_402_payment_required(self):
        """Test privacy check returns False on 402 Payment Required."""
        check = PrivacyCheck("Test Service", "https://example.com/privacy")
        
        with patch('urllib.request.urlopen') as mock_urlopen:
            mock_urlopen.side_effect = urllib.error.HTTPError(
                "https://example.com/privacy", 402, "Payment Required", {}, None
            )
            
            result = check.check()
            self.assertFalse(result)
    
    def test_privacy_check_404_not_found(self):
        """Test privacy check returns False on 404 Not Found."""
        check = PrivacyCheck("Test Service", "https://example.com/privacy")
        
        with patch('urllib.request.urlopen') as mock_urlopen:
            mock_urlopen.side_effect = urllib.error.HTTPError(
                "https://example.com/privacy", 404, "Not Found", {}, None
            )
            
            result = check.check()
            self.assertFalse(result)
    
    def test_health_check_success(self):
        """Test health check with successful response."""
        check = HealthCheck("Test Service", "https://example.com/health")
        
        with patch('urllib.request.urlopen') as mock_urlopen:
            mock_response = MagicMock()
            mock_response.status = 200
            mock_response.__enter__ = MagicMock(return_value=mock_response)
            mock_response.__exit__ = MagicMock(return_value=False)
            mock_urlopen.return_value = mock_response
            
            result = check.check()
            self.assertTrue(result)
    
    def test_health_check_failure(self):
        """Test health check with failed response."""
        check = HealthCheck("Test Service", "https://example.com/health")
        
        with patch('urllib.request.urlopen') as mock_urlopen:
            mock_urlopen.side_effect = urllib.error.HTTPError(
                "https://example.com/health", 503, "Service Unavailable", {}, None
            )
            
            result = check.check()
            self.assertFalse(result)
    
    def test_fleet_sentinel_runs_all_checks(self):
        """Test FleetSentinel runs all registered checks."""
        sentinel = FleetSentinel()
        
        check1 = HealthCheck("Service 1", "https://example1.com/health")
        check2 = HealthCheck("Service 2", "https://example2.com/health")
        
        sentinel.add_check(check1)
        sentinel.add_check(check2)
        
        with patch('urllib.request.urlopen') as mock_urlopen:
            mock_response = MagicMock()
            mock_response.status = 200
            mock_response.__enter__ = MagicMock(return_value=mock_response)
            mock_response.__exit__ = MagicMock(return_value=False)
            mock_urlopen.return_value = mock_response
            
            results = sentinel.run_checks()
            
            self.assertIn("Service 1", results)
            self.assertIn("Service 2", results)
            self.assertTrue(results["Service 1"]["healthy"])
            self.assertTrue(results["Service 2"]["healthy"])
    
    def test_fleet_sentinel_get_failures(self):
        """Test FleetSentinel correctly identifies failures."""
        sentinel = FleetSentinel()
        
        check1 = HealthCheck("Healthy Service", "https://example.com/health")
        check2 = HealthCheck("Unhealthy Service", "https://example.com/health")
        
        sentinel.add_check(check1)
        sentinel.add_check(check2)
        
        with patch('urllib.request.urlopen') as mock_urlopen:
            # First call succeeds
            mock_response = MagicMock()
            mock_response.status = 200
            mock_response.__enter__ = MagicMock(return_value=mock_response)
            mock_response.__exit__ = MagicMock(return_value=False)
            
            # Second call fails
            def side_effect(*args, **kwargs):
                if "Unhealthy" in str(args):
                    raise urllib.error.HTTPError(
                        "https://example.com/health", 503, "Service Unavailable", {}, None
                    )
                return mock_response
            
            mock_urlopen.side_effect = side_effect
            
            sentinel.run_checks()
            failures = sentinel.get_failures()
            
            self.assertEqual(len(failures), 1)
            self.assertEqual(failures[0]['name'], "Unhealthy Service")
    
    def test_sql_formatter_privacy_check(self):
        """Test SQL Formatter privacy check function."""
        with patch('urllib.request.urlopen') as mock_urlopen:
            mock_response = MagicMock()
            mock_response.status = 200
            mock_response.__enter__ = MagicMock(return_value=mock_response)
            mock_response.__exit__ = MagicMock(return_value=False)
            mock_urlopen.return_value = mock_response
            
            result = check_sql_formatter_privacy()
            self.assertTrue(result)
    
    def test_sql_formatter_privacy_check_402(self):
        """Test SQL Formatter privacy check fails on 402."""
        with patch('urllib.request.urlopen') as mock_urlopen:
            mock_urlopen.side_effect = urllib.error.HTTPError(
                "https://othrys.be/legal/privacy", 402, "Payment Required", {}, None
            )
            
            result = check_sql_formatter_privacy()
            self.assertFalse(result)
    
    def test_dialect_beautifier_privacy_check(self):
        """Test Dialect Beautifier privacy check function."""
        with patch('urllib.request.urlopen') as mock_urlopen:
            mock_response = MagicMock()
            mock_response.status = 200
            mock_response.__enter__ = MagicMock(return_value=mock_response)
            mock_response.__exit__ = MagicMock(return_value=False)
            mock_urlopen.return_value = mock_response
            
            result = check_dialect_beautifier_privacy()
            self.assertTrue(result)
    
    def test_dialect_beautifier_privacy_check_402(self):
        """Test Dialect Beautifier privacy check fails on 402."""
        with patch('urllib.request.urlopen') as mock_urlopen:
            mock_urlopen.side_effect = urllib.error.HTTPError(
                "https://othrys.be/legal/privacy", 402, "Payment Required", {}, None
            )
            
            result = check_dialect_beautifier_privacy()
            self.assertFalse(result)
    
    def test_run_fleet_sentinel_returns_results(self):
        """Test run_fleet_sentinel returns proper structure."""
        with patch('urllib.request.urlopen') as mock_urlopen:
            mock_response = MagicMock()
            mock_response.status = 200
            mock_response.__enter__ = MagicMock(return_value=mock_response)
            mock_response.__exit__ = MagicMock(return_value=False)
            mock_urlopen.return_value = mock_response
            
            result = run_fleet_sentinel()
            
            self.assertIn('results', result)
            self.assertIn('failures', result)
            self.assertIn('timestamp', result)
            self.assertIn('SQL Formatter Privacy', result['results'])
            self.assertIn('SQL Formatter Health', result['results'])
            self.assertIn('Dialect Beautifier Privacy', result['results'])
            self.assertIn('Dialect Beautifier Health', result['results'])
    
    def test_run_fleet_sentinel_detects_failures(self):
        """Test run_fleet_sentinel detects privacy failures."""
        with patch('urllib.request.urlopen') as mock_urlopen:
            # Privacy check fails with 402
            mock_urlopen.side_effect = urllib.error.HTTPError(
                "https://othrys.be/legal/privacy", 402, "Payment Required", {}, None
            )
            
            result = run_fleet_sentinel()
            
            self.assertEqual(len(result['failures']), 2)
            failure_names = [f['name'] for f in result['failures']]
            self.assertIn('SQL Formatter Privacy', failure_names)
            self.assertIn('Dialect Beautifier Privacy', failure_names)


if __name__ == '__main__':
    unittest.main()
