from pages.base_page import BasePage


class LoginPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.email_input = page.get_by_placeholder("your@email.com")
        self.password_input = page.get_by_placeholder("Secure password")
        self.continue_button = page.get_by_role("button", name="Continue")
        self.sign_in_heading = page.get_by_text("Sign in to your account")

    def open(self, base_url: str) -> "LoginPage":
        self.goto(base_url)
        self.expect_visible(self.sign_in_heading, "Sign in heading")
        return self

    def login(self, username: str, password: str) -> None:
        self.fill(self.email_input, username, "email address")
        self.fill(self.password_input, password, "password", redact=True)
        self.screenshot("login_credentials_entered")
        self.click(self.continue_button, "Continue button")
        self.wait_for_url("**/dashboard**")
        
