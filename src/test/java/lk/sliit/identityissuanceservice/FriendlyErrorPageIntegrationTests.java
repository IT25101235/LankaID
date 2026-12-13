package lk.sliit.identityissuanceservice;

import jakarta.servlet.http.HttpSession;
import lk.sliit.identityissuanceservice.Admin_Mgmt.Model.SystemMaintenance;
import lk.sliit.identityissuanceservice.Admin_Mgmt.Service.AdminAccountService;
import lk.sliit.identityissuanceservice.Admin_Mgmt.Service.MaintenanceModeFilter;
import lk.sliit.identityissuanceservice.Admin_Mgmt.Service.OfficerAccountService;
import lk.sliit.identityissuanceservice.Admin_Mgmt.Service.SystemMaintenanceService;
import lk.sliit.identityissuanceservice.Citizen_Support_And_Service_Mgmt.Service.CitizenSupportService;
import lk.sliit.identityissuanceservice.Notification_Mgmt.Service.NotificationService;
import lk.sliit.identityissuanceservice.Notification_Mgmt.Service.PublicAnnouncementService;
import lk.sliit.identityissuanceservice.User_Mgmt.Controller.CitizenNavigationAdvice;
import lk.sliit.identityissuanceservice.User_Mgmt.Controller.GlobalExceptionHandler;
import lk.sliit.identityissuanceservice.User_Mgmt.Controller.UserController;
import lk.sliit.identityissuanceservice.User_Mgmt.Service.UserAccountService;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.autoconfigure.EnableAutoConfiguration;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.TestComponent;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Import;
import org.springframework.dao.DataAccessResourceFailureException;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Controller;
import org.springframework.transaction.CannotCreateTransactionException;
import org.springframework.web.bind.annotation.GetMapping;

import java.net.CookieManager;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.Optional;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.Mockito.clearInvocations;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.reset;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;

/** Real servlet error dispatch and Thymeleaf rendering, without a running database. */
@SpringBootTest(classes = FriendlyErrorPageIntegrationTests.TestApplication.class,
        webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class FriendlyErrorPageIntegrationTests {

    @LocalServerPort private int port;
    @Autowired private SystemMaintenanceService maintenance;
    @Autowired private UserAccountService accounts;
    @Autowired private AdminAccountService admins;
    @Autowired private NotificationService notifications;
    @Autowired private CitizenSupportService support;
    private HttpClient client;

    @BeforeEach
    void setUp() {
        reset(maintenance, accounts, admins, notifications, support);
        SystemMaintenance settings = new SystemMaintenance();
        settings.setMaintenanceActive(false);
        settings.setMaintenanceMessage(SystemMaintenanceService.DEFAULT_MESSAGE);
        when(maintenance.getSettings()).thenReturn(settings);
        client = HttpClient.newBuilder().cookieHandler(new CookieManager()).build();
    }

    @Test
    void loginPageShowsFriendlyMessageWhenTheDatabaseCannotStartATransaction() throws Exception {
        when(maintenance.getSettings()).thenThrow(new CannotCreateTransactionException("private database details"));
        assertFriendly(send("GET", "/login", null, "text/html"), 503);
    }

    @Test
    void citizenLoginFailureDoesNotReportIncorrectCredentials() throws Exception {
        when(accounts.authenticateCitizen("citizen@example.com", "Password123!"))
                .thenThrow(new DataAccessResourceFailureException("private database details"));
        HttpResponse<String> response = send("POST", "/login",
                "email=citizen%40example.com&password=Password123%21", "text/html");
        assertFriendly(response, 503);
        assertFalse(response.body().contains("Invalid email or password"));
    }

    @Test
    void incorrectPasswordStaysOnTheLoginFormInsteadOfShowingTheErrorPage() throws Exception {
        when(accounts.authenticateCitizen("citizen@example.com", "WrongPassword!"))
                .thenReturn(Optional.empty());
        HttpResponse<String> response = send("POST", "/login",
                "email=citizen%40example.com&password=WrongPassword%21", "text/html");
        assertEquals(200, response.statusCode());
        assertTrue(response.body().contains("Invalid email or password."));
        assertFalse(response.body().contains("Something went wrong"));
    }

    @Test
    void emptyLoginInputsKeepTheirFieldValidationMessages() throws Exception {
        HttpResponse<String> response = send("POST", "/login", "email=&password=", "text/html");
        assertEquals(200, response.statusCode());
        assertTrue(response.body().contains("Citizen email is required."));
        assertTrue(response.body().contains("Password is required."));
        assertFalse(response.body().contains("Something went wrong"));
        verifyNoInteractions(accounts);
    }

    @Test
    void invalidOfficerRoleKeepsItsValidationMessage() throws Exception {
        HttpResponse<String> response = send("POST", "/login/officer",
                "role=invalid&email=officer%40example.com&password=Password123%21", "text/html");
        assertEquals(200, response.statusCode());
        assertTrue(response.body().contains("Please select a valid officer role."));
        assertFalse(response.body().contains("Something went wrong"));
    }

    @Test
    void administratorLoginAlsoShowsTheFriendlyPage() throws Exception {
        when(admins.authenticateAdmin("admin@example.com", "Password123!"))
                .thenThrow(new DataAccessResourceFailureException("private database details"));
        assertFriendly(send("POST", "/login/officer",
                "role=admin&email=admin%40example.com&password=Password123%21", "text/html"), 503);
    }

    @Test
    void maintenanceFilterFailureUsesTheSamePageWithoutEnteringTheController() throws Exception {
        when(maintenance.isMaintenanceActive())
                .thenThrow(new DataAccessResourceFailureException("private database details"));
        assertFriendly(send("GET", "/test/unexpected", null, "text/html"), 503);
    }

    @Test
    void unexpectedControllerFailureUsesTheFallbackTemplate() throws Exception {
        assertFriendly(send("GET", "/test/unexpected", null, "text/html"), 500);
    }

    @Test
    void fallbackPageForSignedInCitizensDoesNotQueryDatabaseCounters() throws Exception {
        assertEquals(204, send("GET", "/test/citizen-session", null, "text/html").statusCode());
        clearInvocations(notifications, support);
        when(notifications.getUnreadCount(25))
                .thenThrow(new DataAccessResourceFailureException("private database details"));
        assertFriendly(send("GET", "/error", null, "text/html"), 500);
        verifyNoInteractions(notifications, support);
    }

    @Test
    void failureWhileLoadingCitizenNavigationUsesTheFriendlyPage() throws Exception {
        send("GET", "/test/citizen-session", null, "text/html");
        when(notifications.getUnreadCount(25))
                .thenThrow(new DataAccessResourceFailureException("private database details"));
        assertFriendly(send("GET", "/login", null, "text/html"), 503);
    }

    @Test
    void jsonRequestsKeepTheirErrorResponseFormat() throws Exception {
        HttpResponse<String> response = send("GET", "/test/unexpected", null, "application/json");
        assertEquals(500, response.statusCode());
        assertTrue(response.headers().firstValue("Content-Type").orElse("").contains("application/json"));
        assertFalse(response.body().contains("<html"));
    }

    @Test
    void loginPageLoadsAgainWhenDatabaseAccessRecovers() throws Exception {
        SystemMaintenance settings = new SystemMaintenance();
        settings.setMaintenanceActive(false);
        when(maintenance.getSettings())
                .thenThrow(new DataAccessResourceFailureException("private database details"))
                .thenReturn(settings);
        assertFriendly(send("GET", "/login", null, "text/html"), 503);
        HttpResponse<String> response = send("GET", "/login", null, "text/html");
        assertEquals(200, response.statusCode());
        assertTrue(response.body().contains("Secure Sign In"));
    }

    private HttpResponse<String> send(String method, String path, String body, String accept) throws Exception {
        HttpRequest.Builder request = HttpRequest.newBuilder(URI.create("http://localhost:" + port + path))
                .header("Accept", accept);
        if (body == null) request.GET();
        else request.header("Content-Type", "application/x-www-form-urlencoded")
                .method(method, HttpRequest.BodyPublishers.ofString(body));
        return client.send(request.build(), HttpResponse.BodyHandlers.ofString());
    }

    private void assertFriendly(HttpResponse<String> response, int status) {
        assertEquals(status, response.statusCode());
        assertTrue(response.headers().firstValue("Content-Type").orElse("").contains("text/html"));
        assertTrue(response.body().contains("Something went wrong"));
        assertTrue(response.body().contains("tel:1919"));
        assertFalse(response.body().contains("private database details"));
        assertFalse(response.body().contains("Whitelabel Error Page"));
    }

    @TestComponent
    @Configuration(proxyBeanMethods = false)
    @EnableAutoConfiguration(excludeName = {
            "org.springframework.boot.jdbc.autoconfigure.DataSourceAutoConfiguration",
            "org.springframework.boot.hibernate.autoconfigure.HibernateJpaAutoConfiguration",
            "org.springframework.boot.data.jpa.autoconfigure.DataJpaRepositoriesAutoConfiguration",
            "org.springframework.boot.mail.autoconfigure.MailSenderAutoConfiguration"
    })
    @Import({UserController.class, GlobalExceptionHandler.class, CitizenNavigationAdvice.class,
            MaintenanceModeFilter.class, FailureController.class})
    static class TestApplication {
        @Bean SystemMaintenanceService maintenance() { return mock(SystemMaintenanceService.class); }
        @Bean UserAccountService accounts() { return mock(UserAccountService.class); }
        @Bean AdminAccountService admins() { return mock(AdminAccountService.class); }
        @Bean OfficerAccountService officers() { return mock(OfficerAccountService.class); }
        @Bean PublicAnnouncementService announcements() { return mock(PublicAnnouncementService.class); }
        @Bean NotificationService notifications() { return mock(NotificationService.class); }
        @Bean CitizenSupportService support() { return mock(CitizenSupportService.class); }
    }

    @TestComponent
    @Controller
    static class FailureController {
        @GetMapping("/test/unexpected")
        String unexpectedFailure() { throw new IllegalStateException("private database details"); }

        @GetMapping("/test/citizen-session")
        ResponseEntity<Void> citizenSession(HttpSession session) {
            session.setAttribute("loggedInUserId", 25);
            session.setAttribute("loggedInUserRole", "CITIZEN");
            return ResponseEntity.noContent().build();
        }
    }
}
