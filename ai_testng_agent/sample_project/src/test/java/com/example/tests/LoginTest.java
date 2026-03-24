package com.example.tests;

import com.example.pages.LoginPage;
import io.github.bonigarcia.wdm.WebDriverManager;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.chrome.ChromeOptions;
import org.openqa.selenium.support.ui.WebDriverWait;
import org.testng.Assert;
import org.testng.annotations.*;

import java.time.Duration;

/**
 * Sample LoginTest — used by the AI agent as a "pattern" reference
 * when generating new TestNG test classes.
 *
 * Demonstrates:
 *  • @BeforeClass / @AfterClass WebDriver lifecycle
 *  • WebDriverWait (no Thread.sleep)
 *  • Meaningful Assert messages
 *  • Page Object usage (no raw driver calls in test methods)
 */
public class LoginTest {

    protected WebDriver driver;
    protected WebDriverWait wait;
    protected LoginPage loginPage;

    private static final String BASE_URL = System.getProperty("baseUrl", "https://example.com");
    private static final String VALID_USER = System.getProperty("username", "admin");
    private static final String VALID_PASS = System.getProperty("password", "Admin@123");

    // ── Setup / Teardown ──────────────────────────────────────────────────────

    @BeforeClass
    public void setUp() {
        WebDriverManager.chromedriver().setup();
        ChromeOptions options = new ChromeOptions();
        options.addArguments("--start-maximized");
        // options.addArguments("--headless=new");  // uncomment for CI
        driver = new ChromeDriver(options);
        wait = new WebDriverWait(driver, Duration.ofSeconds(15));
        loginPage = new LoginPage(driver);
    }

    @AfterClass
    public void tearDown() {
        if (driver != null) {
            driver.quit();
        }
    }

    // ── Test methods ──────────────────────────────────────────────────────────

    /**
     * TC-001: Verify successful login with valid credentials.
     */
    @Test(priority = 1, description = "TC-001 — Valid login should navigate to dashboard")
    public void testValidLogin() {
        loginPage.navigateTo(BASE_URL);
        loginPage.login(VALID_USER, VALID_PASS);

        Assert.assertTrue(
            loginPage.isDashboardDisplayed(),
            "Dashboard should be visible after successful login with valid credentials"
        );
    }

    /**
     * TC-002: Verify error message for invalid password.
     */
    @Test(priority = 2, description = "TC-002 — Invalid password should show error message")
    public void testInvalidPassword() {
        loginPage.navigateTo(BASE_URL);
        loginPage.login(VALID_USER, "wrongpassword");

        String errorText = loginPage.getErrorMessage();
        Assert.assertNotNull(errorText, "Error message element should be present for invalid login");
        Assert.assertFalse(
            errorText.isBlank(),
            "Error message text should not be blank after failed login attempt"
        );
    }

    /**
     * TC-003: Verify that the Forgot Password link is clickable.
     */
    @Test(priority = 3, description = "TC-003 — Forgot password link should be present and clickable")
    public void testForgotPasswordLink() {
        loginPage.navigateTo(BASE_URL);
        loginPage.clickForgotPassword();
        Assert.assertTrue(
            driver.getCurrentUrl().contains("forgot"),
            "Clicking Forgot Password should navigate to the password reset page"
        );
    }
}
