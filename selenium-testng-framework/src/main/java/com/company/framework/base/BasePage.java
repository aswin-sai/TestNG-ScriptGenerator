package com.company.framework.base;

import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;
import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.PageFactory;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;

import java.time.Duration;

/**
 * BasePage — parent for all Page Object Model classes.
 *
 * Provides protected helper methods for common Selenium interactions
 * so individual POM classes stay concise.
 */
public abstract class BasePage {

    protected static final Logger log = LogManager.getLogger(BasePage.class);

    protected final WebDriver driver;
    protected final WebDriverWait wait;

    protected BasePage(WebDriver driver) {
        this.driver = driver;
        this.wait = new WebDriverWait(driver, Duration.ofSeconds(15));
        PageFactory.initElements(driver, this);
    }

    // ── Protected helper methods ──────────────────────────────────────────────

    /** Wait for element to be clickable then click it. */
    protected void click(By locator) {
        log.debug("Clicking: {}", locator);
        wait.until(ExpectedConditions.elementToBeClickable(locator)).click();
    }

    /** Wait for element to be visible then clear and type text. */
    protected void sendKeys(By locator, String text) {
        log.debug("Typing '{}' into: {}", text, locator);
        WebElement el = wait.until(ExpectedConditions.visibilityOfElementLocated(locator));
        el.clear();
        el.sendKeys(text);
    }

    /** Wait for element to be visible and return its visible text. */
    protected String getText(By locator) {
        log.debug("Getting text from: {}", locator);
        return wait.until(ExpectedConditions.visibilityOfElementLocated(locator)).getText();
    }

    /** Return true if the element is currently displayed (no wait). */
    protected boolean isDisplayed(By locator) {
        try {
            return driver.findElement(locator).isDisplayed();
        } catch (Exception e) {
            return false;
        }
    }

    /** Wait until element is visible. */
    protected WebElement waitForVisible(By locator) {
        return wait.until(ExpectedConditions.visibilityOfElementLocated(locator));
    }

    /** Wait until element is invisible. */
    protected void waitForInvisible(By locator) {
        wait.until(ExpectedConditions.invisibilityOfElementLocated(locator));
    }
}
