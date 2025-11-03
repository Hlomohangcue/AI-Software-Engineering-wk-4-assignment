"""
Task 2: Automated Testing with AI
Selenium-based Login Page Testing with AI Enhancements

This module demonstrates automated testing using Selenium with AI-enhanced features
including intelligent element detection, adaptive waiting, and smart test reporting.
"""

import time
import json
import logging
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
import os

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class AIEnhancedLoginTester:
    """
    AI-Enhanced Selenium test automation for login functionality.
    
    Features:
    - Intelligent element detection with multiple strategies
    - Adaptive waiting with dynamic timeouts  
    - Smart error recovery and retry mechanisms
    - Comprehensive test reporting with screenshots
    - Pattern recognition for common login page layouts
    """
    
    def __init__(self, headless=False, screenshot_dir="screenshots"):
        """
        Initialize the AI-enhanced test automation framework.
        
        Args:
            headless (bool): Run browser in headless mode
            screenshot_dir (str): Directory to save screenshots
        """
        self.driver = None
        self.wait = None
        self.test_results = []
        self.screenshot_dir = screenshot_dir
        self.headless = headless
        
        # Create screenshot directory
        os.makedirs(screenshot_dir, exist_ok=True)
        
        # AI-like patterns for element detection
        self.login_patterns = {
            'username_selectors': [
                'input[name="username"]',
                'input[name="email"]', 
                'input[name="user"]',
                'input[id*="username"]',
                'input[id*="email"]',
                'input[id*="user"]',
                'input[placeholder*="username" i]',
                'input[placeholder*="email" i]',
                'input[type="email"]',
                'input.username',
                'input.email',
                '#username',
                '#email',
                '#user'
            ],
            'password_selectors': [
                'input[name="password"]',
                'input[name="pass"]',
                'input[id*="password"]',
                'input[id*="pass"]',
                'input[type="password"]',
                'input[placeholder*="password" i]',
                'input.password',
                '#password',
                '#pass'
            ],
            'login_button_selectors': [
                'button[type="submit"]',
                'input[type="submit"]',
                'button:contains("Login")',
                'button:contains("Sign In")',
                'button:contains("Log In")',
                'input[value*="Login" i]',
                'input[value*="Sign In" i]',
                '.login-button',
                '.signin-button',
                '#login',
                '#signin',
                'button.btn-primary',
                'button.submit'
            ]
        }
        
    def setup_driver(self):
        """Setup Chrome WebDriver with optimized options."""
        try:
            chrome_options = Options()
            if self.headless:
                chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.wait = WebDriverWait(self.driver, 10)
            
            logger.info("WebDriver setup successful")
            return True
            
        except Exception as e:
            logger.error(f"WebDriver setup failed: {e}")
            return False
    
    def ai_find_element(self, element_type):
        """
        AI-enhanced element detection using multiple strategies.
        
        Args:
            element_type (str): Type of element ('username', 'password', 'login_button')
            
        Returns:
            WebElement or None: Found element or None if not found
        """
        selectors = self.login_patterns.get(f"{element_type}_selectors", [])
        
        for selector in selectors:
            try:
                # Try CSS selector first
                if selector.startswith(('#', '.', 'input', 'button')):
                    element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if element.is_displayed() and element.is_enabled():
                        logger.info(f"Found {element_type} using selector: {selector}")
                        return element
                        
            except NoSuchElementException:
                continue
                
        # Fallback: Try XPath with text content for buttons
        if element_type == 'login_button':
            xpath_selectors = [
                "//button[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'login')]",
                "//button[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'sign in')]",
                "//input[contains(translate(@value, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'login')]"
            ]
            
            for xpath in xpath_selectors:
                try:
                    element = self.driver.find_element(By.XPATH, xpath)
                    if element.is_displayed() and element.is_enabled():
                        logger.info(f"Found {element_type} using XPath: {xpath}")
                        return element
                except NoSuchElementException:
                    continue
        
        logger.warning(f"Could not find {element_type} element")
        return None
    
    def adaptive_wait_for_element(self, element_type, timeout=10):
        """
        Adaptive waiting strategy that adjusts timeout based on page loading patterns.
        
        Args:
            element_type (str): Type of element to wait for
            timeout (int): Maximum timeout in seconds
            
        Returns:
            WebElement or None: Found element or None if timeout
        """
        start_time = time.time()
        
        # Adaptive timeout based on element type
        if element_type == 'login_button':
            timeout = max(timeout, 15)  # Login buttons often load later
            
        while time.time() - start_time < timeout:
            element = self.ai_find_element(element_type)
            if element:
                return element
            time.sleep(0.5)
            
        return None
    
    def take_screenshot(self, test_name, status=""):
        """Take screenshot for test documentation."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{test_name}_{status}_{timestamp}.png"
            filepath = os.path.join(self.screenshot_dir, filename)
            self.driver.save_screenshot(filepath)
            logger.info(f"Screenshot saved: {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"Failed to take screenshot: {e}")
            return None
    
    def test_login_scenario(self, url, username, password, expected_result="success"):
        """
        Test a complete login scenario with AI-enhanced detection and reporting.
        
        Args:
            url (str): Login page URL
            username (str): Username to test
            password (str): Password to test
            expected_result (str): Expected result ('success' or 'failure')
            
        Returns:
            dict: Test result with details
        """
        test_start_time = time.time()
        test_name = f"login_test_{expected_result}_{int(test_start_time)}"
        
        result = {
            'test_name': test_name,
            'url': url,
            'username': username,
            'expected_result': expected_result,
            'actual_result': None,
            'success': False,
            'duration': 0,
            'screenshots': [],
            'errors': [],
            'element_detection': {
                'username_field': False,
                'password_field': False,
                'login_button': False
            }
        }
        
        try:
            # Navigate to login page
            logger.info(f"Navigating to: {url}")
            self.driver.get(url)
            time.sleep(2)  # Allow page to load
            
            # Take initial screenshot
            screenshot = self.take_screenshot(test_name, "initial")
            if screenshot:
                result['screenshots'].append(screenshot)
            
            # AI-enhanced element detection
            logger.info("Detecting username field...")
            username_field = self.adaptive_wait_for_element('username', timeout=10)
            if username_field:
                result['element_detection']['username_field'] = True
                logger.info("Username field detected successfully")
            else:
                result['errors'].append("Username field not found")
                return result
            
            logger.info("Detecting password field...")
            password_field = self.adaptive_wait_for_element('password', timeout=10)
            if password_field:
                result['element_detection']['password_field'] = True
                logger.info("Password field detected successfully")
            else:
                result['errors'].append("Password field not found")
                return result
                
            logger.info("Detecting login button...")
            login_button = self.adaptive_wait_for_element('login_button', timeout=10)
            if login_button:
                result['element_detection']['login_button'] = True
                logger.info("Login button detected successfully")
            else:
                result['errors'].append("Login button not found")
                return result
            
            # Perform login actions
            logger.info(f"Entering username: {username}")
            username_field.clear()
            username_field.send_keys(username)
            
            logger.info("Entering password")
            password_field.clear()
            password_field.send_keys(password)
            
            # Take screenshot before submission
            screenshot = self.take_screenshot(test_name, "before_submit")
            if screenshot:
                result['screenshots'].append(screenshot)
            
            logger.info("Clicking login button")
            login_button.click()
            
            # Wait for page response
            time.sleep(3)
            
            # Take screenshot after submission
            screenshot = self.take_screenshot(test_name, "after_submit")
            if screenshot:
                result['screenshots'].append(screenshot)
            
            # Analyze result (AI-enhanced success detection)
            current_url = self.driver.current_url
            page_source = self.driver.page_source.lower()
            
            success_indicators = [
                'dashboard', 'welcome', 'profile', 'logout', 'home',
                'success', 'logged in', 'user menu', 'login successful',
                'ai software engineering dashboard', 'tests executed'
            ]
            
            failure_indicators = [
                'error', 'invalid', 'incorrect', 'failed', 'wrong',
                'try again', 'login again', 'authentication failed'
            ]
            
            # Enhanced result detection logic
            page_title = self.driver.title.lower()
            
            # Check for explicit success/failure indicators first
            login_status = None
            try:
                login_status = self.driver.find_element(By.TAG_NAME, 'body').get_attribute('data-login-status')
            except:
                pass
            
            # Primary detection: explicit status attributes
            if login_status == 'success':
                result['actual_result'] = 'success'
            elif login_status == 'failure':
                result['actual_result'] = 'failure'
            # Secondary detection: URL-based (most reliable for success)
            elif 'dashboard.html' in current_url:
                result['actual_result'] = 'success'
            # Tertiary detection: Content-based indicators
            elif any(indicator in page_source for indicator in success_indicators):
                result['actual_result'] = 'success'
            elif any(indicator in page_source for indicator in failure_indicators):
                result['actual_result'] = 'failure'
            elif 'login failed' in page_title:
                result['actual_result'] = 'failure'
            # Quaternary detection: Form validation errors
            else:
                try:
                    error_elements = self.driver.find_elements(By.CSS_SELECTOR, 
                        '.error-message, .alert-danger, .invalid-feedback, [class*="error"]')
                    visible_errors = [e for e in error_elements if e.is_displayed()]
                    if visible_errors:
                        result['actual_result'] = 'failure'
                    elif current_url == url:  # Still on login page
                        result['actual_result'] = 'failure'
                    else:
                        result['actual_result'] = 'unknown'
                except:
                    result['actual_result'] = 'unknown'
            
            # Determine test success
            result['success'] = (result['actual_result'] == expected_result)
            
        except Exception as e:
            logger.error(f"Test execution error: {e}")
            result['errors'].append(str(e))
            result['actual_result'] = 'error'
            
        finally:
            result['duration'] = time.time() - test_start_time
            
        return result
    
    def run_comprehensive_test_suite(self, test_page_url):
        """
        Run comprehensive test suite with various login scenarios.
        
        Args:
            test_page_url (str): URL of the login page to test
            
        Returns:
            dict: Complete test results
        """
        test_scenarios = [
            {
                'name': 'Valid Credentials',
                'username': 'admin',
                'password': 'password123',
                'expected': 'success'
            },
            {
                'name': 'Invalid Username',
                'username': 'wronguser',
                'password': 'password123',
                'expected': 'failure'
            },
            {
                'name': 'Invalid Password',
                'username': 'admin',
                'password': 'wrongpassword',
                'expected': 'failure'
            },
            {
                'name': 'Empty Credentials',
                'username': '',
                'password': '',
                'expected': 'failure'
            },
            {
                'name': 'SQL Injection Attempt',
                'username': "admin' OR '1'='1",
                'password': 'password',
                'expected': 'failure'
            }
        ]
        
        suite_results = {
            'total_tests': len(test_scenarios),
            'passed': 0,
            'failed': 0,
            'errors': 0,
            'test_results': [],
            'summary': {},
            'ai_insights': {}
        }
        
        logger.info(f"Starting comprehensive test suite with {len(test_scenarios)} scenarios")
        
        for scenario in test_scenarios:
            logger.info(f"Running test: {scenario['name']}")
            
            result = self.test_login_scenario(
                test_page_url,
                scenario['username'],
                scenario['password'],
                scenario['expected']
            )
            
            result['scenario_name'] = scenario['name']
            suite_results['test_results'].append(result)
            
            if result['success']:
                suite_results['passed'] += 1
                logger.info(f"✓ Test passed: {scenario['name']}")
            elif result['actual_result'] == 'error':
                suite_results['errors'] += 1
                logger.error(f"✗ Test error: {scenario['name']}")
            else:
                suite_results['failed'] += 1
                logger.warning(f"✗ Test failed: {scenario['name']}")
        
        # AI insights generation
        suite_results['ai_insights'] = self.generate_ai_insights(suite_results)
        
        # Generate summary
        suite_results['summary'] = {
            'success_rate': (suite_results['passed'] / suite_results['total_tests']) * 100,
            'element_detection_rate': self.calculate_element_detection_rate(suite_results),
            'common_issues': self.identify_common_issues(suite_results)
        }
        
        return suite_results
    
    def generate_ai_insights(self, results):
        """Generate AI-powered insights from test results."""
        insights = {
            'patterns_detected': [],
            'recommendations': [],
            'risk_assessment': 'low'
        }
        
        # Pattern analysis
        element_failures = sum(1 for r in results['test_results'] 
                             if not all(r['element_detection'].values()))
        
        if element_failures > 0:
            insights['patterns_detected'].append(
                f"Element detection issues in {element_failures} tests"
            )
            insights['recommendations'].append(
                "Consider updating element selectors or page structure"
            )
        
        # Security analysis
        security_tests = [r for r in results['test_results'] 
                         if 'injection' in r.get('scenario_name', '').lower()]
        
        if security_tests:
            for test in security_tests:
                if test['actual_result'] == 'success':
                    insights['risk_assessment'] = 'high'
                    insights['recommendations'].append(
                        "Critical: SQL injection vulnerability detected"
                    )
        
        return insights
    
    def calculate_element_detection_rate(self, results):
        """Calculate the rate of successful element detection."""
        total_elements = 0
        detected_elements = 0
        
        for result in results['test_results']:
            detection = result['element_detection']
            total_elements += len(detection)
            detected_elements += sum(detection.values())
        
        return (detected_elements / total_elements * 100) if total_elements > 0 else 0
    
    def identify_common_issues(self, results):
        """Identify common issues across test results."""
        issues = []
        
        # Check for element detection problems
        username_failures = sum(1 for r in results['test_results'] 
                               if not r['element_detection']['username_field'])
        password_failures = sum(1 for r in results['test_results'] 
                               if not r['element_detection']['password_field'])
        button_failures = sum(1 for r in results['test_results'] 
                             if not r['element_detection']['login_button'])
        
        if username_failures > 0:
            issues.append(f"Username field detection failed in {username_failures} tests")
        if password_failures > 0:
            issues.append(f"Password field detection failed in {password_failures} tests")
        if button_failures > 0:
            issues.append(f"Login button detection failed in {button_failures} tests")
        
        return issues
    
    def generate_test_report(self, results, output_file="test_report.json"):
        """Generate comprehensive test report."""
        report = {
            'timestamp': datetime.now().isoformat(),
            'test_suite_results': results,
            'environment': {
                'browser': 'Chrome',
                'headless': self.headless,
                'selenium_version': '4.0+'
            }
        }
        
        try:
            with open(output_file, 'w') as f:
                json.dump(report, f, indent=2, default=str)
            logger.info(f"Test report generated: {output_file}")
        except Exception as e:
            logger.error(f"Failed to generate report: {e}")
    
    def cleanup(self):
        """Cleanup WebDriver resources."""
        if self.driver:
            self.driver.quit()
            logger.info("WebDriver cleanup completed")


def create_demo_login_page():
    """Create a demo HTML login page for testing purposes."""
    # The demo page is already created as a separate file
    # Just ensure the path exists
    demo_file = "demo_login_page.html"
    dashboard_file = "dashboard.html"
    
    # Check if files exist, if not create basic versions
    if not os.path.exists(demo_file):
        with open(demo_file, 'w') as f:
            f.write("""<!DOCTYPE html>
<html><head><title>Demo Login</title></head>
<body>
<form id="loginForm">
<input id="username" name="username" placeholder="Username">
<input id="password" name="password" type="password" placeholder="Password">
<button type="submit">Login</button>
</form>
<script>
document.getElementById('loginForm').addEventListener('submit', function(e) {
    e.preventDefault();
    var u = document.getElementById('username').value;
    var p = document.getElementById('password').value;
    if (u === 'admin' && p === 'password123') {
        window.location.href = 'dashboard.html?user=' + u;
    } else {
        alert('Invalid credentials');
    }
});
</script>
</body></html>""")
    
    if not os.path.exists(dashboard_file):
        with open(dashboard_file, 'w') as f:
            f.write("""<!DOCTYPE html>
<html><head><title>Dashboard</title></head>
<body>
<h1>Dashboard - Login Successful!</h1>
<p>Welcome to the AI Software Engineering Dashboard!</p>
<div data-login-success="true">Dashboard loaded</div>
</body></html>""")
    
    return os.path.abspath(demo_file)
    
    demo_file = "demo_login_page.html"
    with open(demo_file, 'w') as f:
        f.write(html_content)
    
    return os.path.abspath(demo_file)


def main():
    """Main execution function."""
    logger.info("Starting AI-Enhanced Login Testing Demo")
    
    # Create demo login page
    demo_page_path = create_demo_login_page()
    demo_url = f"file:///{demo_page_path.replace(os.sep, '/')}"
    
    logger.info(f"Demo login page created: {demo_page_path}")
    logger.info(f"Demo URL: {demo_url}")
    
    # Initialize AI-enhanced tester
    tester = AIEnhancedLoginTester(headless=False)  # Set to True for headless mode
    
    try:
        # Setup WebDriver
        if not tester.setup_driver():
            logger.error("Failed to setup WebDriver")
            return
        
        logger.info("Running comprehensive test suite...")
        
        # Run comprehensive test suite
        results = tester.run_comprehensive_test_suite(demo_url)
        
        # Generate and save test report
        tester.generate_test_report(results, "ai_login_test_report.json")
        
        # Print summary
        print("\n" + "="*60)
        print("AI-ENHANCED LOGIN TESTING RESULTS")
        print("="*60)
        print(f"Total Tests: {results['total_tests']}")
        print(f"Passed: {results['passed']}")
        print(f"Failed: {results['failed']}")
        print(f"Errors: {results['errors']}")
        print(f"Success Rate: {results['summary']['success_rate']:.1f}%")
        print(f"Element Detection Rate: {results['summary']['element_detection_rate']:.1f}%")
        
        print(f"\nAI Insights:")
        for insight in results['ai_insights']['patterns_detected']:
            print(f"  • {insight}")
        
        print(f"\nRecommendations:")
        for rec in results['ai_insights']['recommendations']:
            print(f"  • {rec}")
        
        print(f"\nScreenshots saved in: screenshots/")
        print(f"Detailed report saved as: ai_login_test_report.json")
        
    except Exception as e:
        logger.error(f"Test execution failed: {e}")
        
    finally:
        # Cleanup
        tester.cleanup()
        logger.info("AI-Enhanced Login Testing completed")


if __name__ == "__main__":
    main()