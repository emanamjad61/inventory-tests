import unittest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time

class TestInventoryApp(unittest.TestCase):

    def setUp(self):
        chrome_options = Options()
        chrome_options.add_argument("--headless")  # Required for Jenkins/EC2
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        # Use service to avoid common binary path issues on Windows
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
        except Exception as e:
            print(f"Direct initialization failed, trying with specific settings: {e}")
            self.driver = webdriver.Chrome(options=chrome_options)
        
        self.driver.implicitly_wait(10)
        import os
        self.base_url = os.environ.get("APP_URL", "http://127.0.0.1:5000")

    def tearDown(self):
        self.driver.quit()

    # --- TEST CASES ---

    def test_01_page_title(self):
        self.driver.get(self.base_url)
        self.assertEqual(self.driver.title, "DevOps Inventory App")

    def test_02_h1_text(self):
        self.driver.get(self.base_url)
        header = self.driver.find_element(By.ID, "main-title").text
        self.assertEqual(header, "Inventory Manager")

    def test_03_form_presence(self):
        self.driver.get(self.base_url)
        form = self.driver.find_element(By.ID, "add-form")
        self.assertTrue(form.is_displayed())

    def test_04_input_placeholder_name(self):
        self.driver.get(self.base_url)
        input_field = self.driver.find_element(By.ID, "item-name")
        self.assertEqual(input_field.get_attribute("placeholder"), "Item Name")

    def test_05_input_placeholder_desc(self):
        self.driver.get(self.base_url)
        input_field = self.driver.find_element(By.ID, "item-desc")
        self.assertEqual(input_field.get_attribute("placeholder"), "Description")

    def test_06_add_item_flow(self):
        self.driver.get(self.base_url)
        name_input = self.driver.find_element(By.ID, "item-name")
        name_input.clear()
        name_input.send_keys("Laptop")
        desc_input = self.driver.find_element(By.ID, "item-desc")
        desc_input.clear()
        desc_input.send_keys("Work station")
        self.driver.find_element(By.ID, "submit-btn").click()
        time.sleep(1)  # Wait for redirect
        self.assertIn("Laptop", self.driver.page_source)

    def test_07_item_count_updates(self):
        self.driver.get(self.base_url)
        count_before = int(self.driver.find_element(By.ID, "item-count").text)
        name_input = self.driver.find_element(By.ID, "item-name")
        name_input.clear()
        name_input.send_keys("Phone")
        self.driver.find_element(By.ID, "submit-btn").click()
        time.sleep(1)
        count_after = int(self.driver.find_element(By.ID, "item-count").text)
        self.assertEqual(count_after, count_before + 1)

    def test_08_empty_submission_validation(self):
        # HTML5 'required' check
        self.driver.get(self.base_url)
        input_field = self.driver.find_element(By.ID, "item-name")
        self.assertEqual(input_field.get_attribute("required"), "true")

    def test_09_footer_presence(self):
        self.driver.get(self.base_url)
        footer = self.driver.find_element(By.ID, "footer")
        self.assertTrue(footer.is_displayed())

    def test_10_multiple_adds(self):
        self.driver.get(self.base_url)
        for i in range(3):
            name_input = self.driver.find_element(By.ID, "item-name")
            name_input.clear()
            name_input.send_keys(f"Item {i}")
            self.driver.find_element(By.ID, "submit-btn").click()
            time.sleep(0.5)
        self.assertIn("Item 0", self.driver.page_source)
        self.assertIn("Item 1", self.driver.page_source)
        self.assertIn("Item 2", self.driver.page_source)

    def test_11_delete_link_presence(self):
        self.driver.get(self.base_url)
        name_input = self.driver.find_element(By.ID, "item-name")
        name_input.clear()
        name_input.send_keys("To Delete")
        self.driver.find_element(By.ID, "submit-btn").click()
        time.sleep(0.5)
        delete_links = self.driver.find_elements(By.CLASS_NAME, "delete-link")
        self.assertGreater(len(delete_links), 0)

    def test_12_body_font_check(self):
        self.driver.get(self.base_url)
        body = self.driver.find_element(By.TAG_NAME, "body")
        self.assertIn("Arial", body.value_of_css_property("font-family"))

    def test_13_input_fields_visibility(self):
        self.driver.get(self.base_url)
        self.assertTrue(self.driver.find_element(By.ID, "item-name").is_displayed())
        self.assertTrue(self.driver.find_element(By.ID, "item-desc").is_displayed())

    def test_14_button_text(self):
        self.driver.get(self.base_url)
        btn_text = self.driver.find_element(By.ID, "submit-btn").text
        self.assertEqual(btn_text, "Add Item")

    def test_15_clean_url_after_add(self):
        self.driver.get(self.base_url)
        self.driver.find_element(By.ID, "item-name").send_keys("URL Test")
        self.driver.find_element(By.ID, "submit-btn").click()
        # Should redirect back to / instead of staying on /add
        self.assertTrue(self.driver.current_url.endswith("/"))

if __name__ == "__main__":
    unittest.main()
