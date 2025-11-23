import csv
import time
import unittest
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import (
    SessionNotCreatedException,
    WebDriverException,
    ElementNotInteractableException,
)

class TestDessertShop(unittest.TestCase):
    
    def setUp(self):
        """Runs before EACH test method - special name"""
        # Set up Chrome options for CI environment
        options = Options()
        options.add_argument('--headless')  # Essential for CI
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        options.add_argument('--disable-extensions')
        options.add_argument('--disable-popup-blocking')
        
        # Use the system Chrome that GitHub Actions provides
        # Let Selenium Manager handle the driver automatically
        self.driver = webdriver.Chrome(options=options)
        
        # Update the URL to use localhost instead of file://
        self.base_url = "http://localhost:8000/webapp.html"
        
        # Explicit wait helper
        self.wait = WebDriverWait(self.driver, 10)
        
        # Create reports directory
        os.makedirs('reports', exist_ok=True)
    
    def tearDown(self):
        """Runs after EACH test method - special name"""
        time.sleep(2)  # Wait for 2 seconds
        self.driver.close()  # Always close the browser
    
    def load_test_cases(self, csv_file):
        """Load test cases from CSV file"""
        test_cases = []
        with open(csv_file, 'r', newline='') as file:
            reader = csv.DictReader(file)
            for row in reader:
                test_cases.append(row)
        return test_cases
    
    def take_bill_screenshot(self, test_id, status):
        """Take screenshot of just the bill summary section"""
        try:
            # Find the bill summary element
            bill_summary = self.driver.find_element(By.ID, "billSummary")
            
            # Scroll to make sure bill is visible
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", bill_summary)
            time.sleep(0.5)
            
            # Take screenshot of just the bill section
            bill_screenshot_name = f"reports/test_case_{test_id}_{status}_bill.png"
            bill_summary.screenshot(bill_screenshot_name)
            print(f"Bill screenshot saved: {bill_screenshot_name}")
            return True
        except Exception as e:
            print(f"Could not capture bill screenshot: {str(e)}")
            return False
        
    def run_single_test_case(self, test_case):
        """Run a single test case"""
        test_id = test_case['test_id']
        description = test_case['description']
        
        print(f"\nRunning Test Case {test_id}: {description}")
        
        # Navigate to the web application using localhost
        self.driver.get(self.base_url)
        
        # Wait for page to load
        time.sleep(2)
        
        # Parse quantities
        quantities = [
            test_case['qty1'], test_case['qty2'], test_case['qty3'], test_case['qty4'],
            test_case['qty5'], test_case['qty6'], test_case['qty7'], test_case['qty8']
        ]
        
        # Apply or remove discount as needed using visible slider element
        discount_applied = test_case['discount_applied'].lower() == 'true'
        toggle_input = self.driver.find_element(By.ID, "discountToggle")
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", toggle_input)
        current = toggle_input.is_selected()
        target = discount_applied
        if current != target:
            try:
                slider = self.wait.until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "#discountToggle + .slider"))
                )
                slider.click()
            except ElementNotInteractableException:
                # Fallback: JS click on the hidden checkbox
                self.driver.execute_script("arguments[0].click();", toggle_input)
            time.sleep(0.5)
        
        # Enter quantities for each menu item
        for i, quantity in enumerate(quantities, 1):
            quantity_input = self.driver.find_element(By.ID, f"item-{i}")
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", quantity_input)
            quantity_input.clear()
            time.sleep(0.2)
            if int(quantity) > 0:
                quantity_input.send_keys(str(quantity))
        
        # Wait before calculating
        time.sleep(1)
        
        # Click calculate button
        calculate_btn = self.driver.find_element(By.ID, "calculateBtn")
        calculate_btn.click()
        
        # Wait for results
        time.sleep(1)
        
        # Get actual results
        try:
            subtotal_text = self.driver.find_element(By.ID, "subtotal").text.replace("RM ", "")
            tax_text = self.driver.find_element(By.ID, "taxAmount").text.replace("RM ", "")
            total_text = self.driver.find_element(By.ID, "totalAmount").text.replace("RM ", "")
            
            actual_subtotal = float(subtotal_text)
            actual_tax = float(tax_text)
            actual_total = float(total_text)
        except:
            actual_subtotal, actual_tax, actual_total = 0.00, 0.00, 0.00
        
        # Expected results
        expected_subtotal = float(test_case['expected_subtotal'])
        expected_tax = float(test_case['expected_tax'])
        expected_total = float(test_case['expected_total'])
        
        # Print results
        print(f"Expected: Subtotal=RM {expected_subtotal:.2f}, Tax=RM {expected_tax:.2f}, Total=RM {expected_total:.2f}")
        print(f"Actual:   Subtotal=RM {actual_subtotal:.2f}, Tax=RM {actual_tax:.2f}, Total=RM {actual_total:.2f}")
        
        # Take full screenshot
        status = "PASS" if (abs(actual_subtotal - expected_subtotal) < 0.01 and 
                        abs(actual_tax - expected_tax) < 0.01 and 
                        abs(actual_total - expected_total) < 0.01) else "FAIL"
        
        screenshot_name = f"reports/test_case_{test_id}_{status}.png"
        self.driver.save_screenshot(screenshot_name)
        print(f"Full screenshot saved: {screenshot_name}")
        
        # Take bill-specific screenshot
        self.take_bill_screenshot(test_id, status)
        
        print(f"Status: {status}")
        
        return status == "PASS"
    
    def test_all_cases(self):
        """Test all cases from CSV file"""
        # Load test cases
        test_cases = self.load_test_cases("test_cases.csv")
        
        passed_count = 0
        failed_count = 0
        
        for test_case in test_cases:
            try:
                if self.run_single_test_case(test_case):
                    passed_count += 1
                else:
                    failed_count += 1
            except Exception as e:
                print(f"ERROR in Test Case {test_case['test_id']}: {str(e)}")
                failed_count += 1
        
        # Print summary
        print("\n" + "=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        total_tests = len(test_cases)
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_count}")
        print(f"Failed: {failed_count}")
        success_rate = (passed_count / total_tests) * 100 if total_tests > 0 else 0
        print(f"Success Rate: {success_rate:.1f}%")
        
        # Final assertion (optional)
        self.assertEqual(failed_count, 0, f"{failed_count} test(s) failed")

if __name__ == "__main__":
    # Run with unittest
    unittest.main()