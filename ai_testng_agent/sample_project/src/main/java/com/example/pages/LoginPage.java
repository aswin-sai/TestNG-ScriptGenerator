package com.example.pages;

import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.FindBy;
import org.openqa.selenium.support.PageFactory;
import org.openqa.selenium.support.ui.WebDriverWait;
import java.time.Duration;

/**
 * Page Object Model for the Login page.
 * Demonstrates @FindBy locators that the AI agent will extract and reuse.
 */
public class LoginPage {

    private final WebDriver driver;
    private final WebDriverWait wait;

    // ── Locators ──────────────────────────────────────────────────────────────

    @FindBy(id = "username")
    private WebElement usernameField;

    @FindBy(id = "password")
    private WebElement passwordField;

    @FindBy(id = "loginButton")
    private WebElement loginButton;

    @FindBy(id = "errorMessage")
    private WebElement errorMessage;

    @FindBy(css = ".dashboard-header")
    private WebElement dashboardHeader;

    @FindBy(xpath = "//a[@id='forgotPasswordLink']")
    private WebElement forgotPasswordLink;

    // ── Constructor ───────────────────────────────────────────────────────────

    public LoginPage(WebDriver driver) {
        this.driver = driver;
        this.wait = new WebDriverWait(driver, Duration.ofSeconds(10));
        PageFactory.initElements(driver, this);
    }

    // ── Actions ───────────────────────────────────────────────────────────────

    /** Navigate to the login page URL. */
    public void navigateTo(String baseUrl) {
        driver.get(baseUrl + "/login");
    }

    /** Enter text into the username field. */
    public void enterUsername(String username) {
        usernameField.clear();
        usernameField.sendKeys(username);
    }

    /** Enter text into the password field. */
    public void enterPassword(String password) {
        passwordField.clear();
        passwordField.sendKeys(password);
    }

    /** Click the Login button. */
    public void clickLogin() {
        loginButton.click();
    }

    /**
     * Full login flow convenience method.
     * @param username user name
     * @param password plain-text password
     */
    public void login(String username, String password) {
        enterUsername(username);
        enterPassword(password);
        clickLogin();
    }

    /** Returns the text of the error message element if visible. */
    public String getErrorMessage() {
        return errorMessage.getText();
    }

    /** Returns true if the dashboard header is displayed (login success). */
    public boolean isDashboardDisplayed() {
        try {
            return dashboardHeader.isDisplayed();
        } catch (Exception e) {
            return false;
        }
    }

    /** Click the 'Forgot Password' link. */
    public void clickForgotPassword() {
        forgotPasswordLink.click();
    }
}
