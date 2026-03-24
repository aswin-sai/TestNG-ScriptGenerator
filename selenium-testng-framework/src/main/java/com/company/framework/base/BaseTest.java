package com.company.framework.base;

import io.github.bonigarcia.wdm.WebDriverManager;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;
import org.openqa.selenium.OutputType;
import org.openqa.selenium.TakesScreenshot;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.chrome.ChromeOptions;
import org.openqa.selenium.support.ui.WebDriverWait;
import org.testng.annotations.AfterClass;
import org.testng.annotations.BeforeClass;

import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardCopyOption;
import java.time.Duration;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;

/**
 * BaseTest — all AI-generated TestNG test classes should extend this.
 *
 * Provides:
 *  • ChromeDriver setup via WebDriverManager
 *  • WebDriverWait with configurable timeout
 *  • Screenshot utility
 */
public abstract class BaseTest {

    protected static final Logger log = LogManager.getLogger(BaseTest.class);

    protected WebDriver driver;
    protected WebDriverWait wait;

    protected static final String BASE_URL =
            System.getProperty("baseUrl", "https://example.com");
    protected static final int WAIT_TIMEOUT_SEC =
            Integer.parseInt(System.getProperty("waitTimeout", "15"));

    private static final String SCREENSHOT_DIR = "test-output/screenshots";

    // ── Lifecycle ─────────────────────────────────────────────────────────────

    @BeforeClass
    public void setUp() {
        log.info("Setting up ChromeDriver via WebDriverManager …");
        WebDriverManager.chromedriver().setup();

        ChromeOptions options = new ChromeOptions();
        options.addArguments("--start-maximized");
        if (Boolean.parseBoolean(System.getProperty("headless", "false"))) {
            options.addArguments("--headless=new", "--disable-gpu");
        }

        driver = new ChromeDriver(options);
        driver.manage().timeouts().implicitlyWait(Duration.ofSeconds(5));
        wait = new WebDriverWait(driver, Duration.ofSeconds(WAIT_TIMEOUT_SEC));

        log.info("Browser launched. Base URL: {}", BASE_URL);
    }

    @AfterClass
    public void tearDown() {
        if (driver != null) {
            log.info("Closing browser …");
            driver.quit();
        }
    }

    // ── Utilities ─────────────────────────────────────────────────────────────

    /**
     * Capture a screenshot and save it to {@value #SCREENSHOT_DIR}.
     *
     * @param testName  Name used as the file prefix.
     * @return          Absolute path of the saved PNG, or empty string on failure.
     */
    public String takeScreenshot(String testName) {
        try {
            File src = ((TakesScreenshot) driver).getScreenshotAs(OutputType.FILE);
            String timestamp = LocalDateTime.now()
                    .format(DateTimeFormatter.ofPattern("yyyyMMdd_HHmmss"));
            String fileName = testName + "_" + timestamp + ".png";
            Path destDir = Paths.get(SCREENSHOT_DIR);
            Files.createDirectories(destDir);
            Path dest = destDir.resolve(fileName);
            Files.copy(src.toPath(), dest, StandardCopyOption.REPLACE_EXISTING);
            log.info("Screenshot saved: {}", dest.toAbsolutePath());
            return dest.toAbsolutePath().toString();
        } catch (IOException e) {
            log.error("Failed to take screenshot for '{}': {}", testName, e.getMessage());
            return "";
        }
    }
}
