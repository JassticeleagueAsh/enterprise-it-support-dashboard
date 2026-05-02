from datetime import timedelta

from django.contrib.auth.models import User
from django.db import models
from django.db.models import Count
from django.utils import timezone


class Ticket(models.Model):
    PRIORITY_CHOICES = [
        ("Low", "Low"),
        ("Medium", "Medium"),
        ("High", "High"),
        ("Critical", "Critical"),
    ]

    STATUS_CHOICES = [
        ("Open", "Open"),
        ("In Progress", "In Progress"),
        ("Escalated", "Escalated"),
        ("Resolved", "Resolved"),
    ]

    CATEGORY_CHOICES = [
        ("Windows Support", "Windows Support"),
        ("Microsoft 365", "Microsoft 365"),
        ("Entra ID / Access", "Entra ID / Access"),
        ("Intune / Device Management", "Intune / Device Management"),
        ("Security Incident", "Security Incident"),
        ("Meeting Room Technology", "Meeting Room Technology"),
    ]

    title = models.CharField(max_length=150)
    user_name = models.CharField(max_length=100)
    user_location = models.CharField(max_length=100)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Open",
    )

    description = models.TextField()
    root_cause = models.TextField(blank=True)
    resolution_steps = models.TextField(blank=True)
    escalation_notes = models.TextField(blank=True)
    preventative_action = models.TextField(blank=True)

    ai_recommendation = models.TextField(blank=True)

    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_tickets",
    )

    resolved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="resolved_tickets",
    )

    sla_due = models.DateTimeField(blank=True, null=True)
    resolved_at = models.DateTimeField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def set_sla_due_date(self):
        if self.priority == "Critical":
            return timezone.now() + timedelta(hours=4)
        if self.priority == "High":
            return timezone.now() + timedelta(hours=8)
        if self.priority == "Medium":
            return timezone.now() + timedelta(days=1)

        return timezone.now() + timedelta(days=3)

    def auto_assign_agent(self):
        category_agent_map = {
            "Windows Support": ["windows_agent"],
            "Microsoft 365": ["m365_agent"],
            "Entra ID / Access": ["identity_agent"],
            "Intune / Device Management": ["device_agent"],
            "Security Incident": ["security_agent"],
            "Meeting Room Technology": ["av_agent"],
        }

        usernames = category_agent_map.get(self.category, [])

        agent = (
            User.objects.filter(username__in=usernames)
            .annotate(workload=Count("assigned_tickets"))
            .order_by("workload")
            .first()
        )

        if agent and not self.assigned_to:
            self.assigned_to = agent

    def should_auto_escalate(self):
        if self.status == "Resolved":
            return False

        if not self.sla_due:
            return False

        time_left = self.sla_due - timezone.now()
        return time_left <= timedelta(hours=2)

    def auto_escalate(self):
        if not self.should_auto_escalate():
            return

        security_agent = User.objects.filter(
            username="security_agent"
        ).first()

        self.status = "Escalated"

        if security_agent:
            self.assigned_to = security_agent

        if not self.escalation_notes:
            self.escalation_notes = (
                "Ticket automatically escalated because the SLA "
                "was close to breach or already breached."
            )

    def generate_ai_recommendation(self):
        recommendations = {
            "Microsoft 365": (
                "Likely root cause: Microsoft 365 authentication, cached "
                "credentials, licence assignment, or service availability.\n\n"
                "Recommended troubleshooting steps:\n"
                "1. Confirm the user has an active Microsoft 365 licence.\n"
                "2. Check whether the issue affects Teams, Outlook, "
                "OneDrive, or SharePoint only.\n"
                "3. Sign the user out and back into Microsoft 365 apps.\n"
                "4. Clear cached credentials and restart the affected app.\n"
                "5. Check Microsoft 365 service health if multiple users "
                "are affected.\n\n"
                "Escalation recommendation: Escalate to the Microsoft 365 "
                "administrator if licensing, tenant-wide outage, or access "
                "policy issues are suspected.\n\n"
                "Preventative action: Document the fix, monitor recurring "
                "authentication issues, and educate users on reporting "
                "Microsoft 365 sign-in problems early."
            ),
            "Windows Support": (
                "Likely root cause: Local Windows profile issue, driver "
                "problem, software conflict, update failure, or endpoint "
                "performance issue.\n\n"
                "Recommended troubleshooting steps:\n"
                "1. Restart the device and confirm the issue still occurs.\n"
                "2. Check Windows updates, disk space, and device health.\n"
                "3. Review Device Manager for driver warnings.\n"
                "4. Test with another user profile if login/profile issues "
                "are suspected.\n"
                "5. Check event logs for recurring system errors.\n\n"
                "Escalation recommendation: Escalate if hardware failure, "
                "domain profile corruption, or repeated blue-screen issues "
                "are detected.\n\n"
                "Preventative action: Keep Windows updates, drivers, and "
                "endpoint maintenance procedures documented and current."
            ),
            "Entra ID / Access": (
                "Likely root cause: Incorrect permissions, disabled account, "
                "conditional access policy, MFA issue, or group membership "
                "misconfiguration.\n\n"
                "Recommended troubleshooting steps:\n"
                "1. Confirm the user account is active in Entra ID.\n"
                "2. Check group memberships and assigned roles.\n"
                "3. Review MFA status and recent sign-in activity.\n"
                "4. Check conditional access rules affecting the user.\n"
                "5. Confirm whether access works from another device or "
                "network.\n\n"
                "Escalation recommendation: Escalate to identity admin if "
                "conditional access, role permissions, or suspicious sign-in "
                "activity is involved.\n\n"
                "Preventative action: Maintain clear access request and "
                "approval documentation for permission changes."
            ),
            "Intune / Device Management": (
                "Likely root cause: Device not enrolled correctly, policy "
                "sync failure, compliance rule failure, or Autopilot "
                "deployment issue.\n\n"
                "Recommended troubleshooting steps:\n"
                "1. Confirm the device is enrolled in Intune.\n"
                "2. Check device compliance status.\n"
                "3. Trigger a manual policy sync.\n"
                "4. Review assigned configuration profiles and compliance "
                "policies.\n"
                "5. Confirm the user is correctly assigned to the device.\n\n"
                "Escalation recommendation: Escalate if Autopilot deployment "
                "fails repeatedly or policies conflict.\n\n"
                "Preventative action: Keep device provisioning steps, "
                "compliance policies, and known fixes documented."
            ),
            "Security Incident": (
                "Likely root cause: Suspicious sign-in, malware alert, "
                "phishing attempt, compromised credentials, or risky device "
                "activity.\n\n"
                "Recommended troubleshooting steps:\n"
                "1. Treat the ticket as high priority until ruled safe.\n"
                "2. Gather user details, timestamps, and affected systems.\n"
                "3. Check sign-in logs and device activity.\n"
                "4. Reset password and revoke sessions if compromise is "
                "suspected.\n"
                "5. Escalate to cyber-security provider or security team.\n\n"
                "Escalation recommendation: Immediate escalation is advised "
                "for suspected compromise, malware, or phishing.\n\n"
                "Preventative action: Document the incident, user education "
                "steps, and any security controls improved afterward."
            ),
            "Meeting Room Technology": (
                "Likely root cause: Display connection issue, Teams Room "
                "device problem, audio/video device failure, cable issue, or "
                "network connectivity problem.\n\n"
                "Recommended troubleshooting steps:\n"
                "1. Check power, display input, HDMI/USB-C cables, and "
                "network connection.\n"
                "2. Restart the meeting room device.\n"
                "3. Test microphone, camera, and speaker output.\n"
                "4. Confirm Teams Room sign-in status.\n"
                "5. Test with another laptop if external connection issues "
                "are reported.\n\n"
                "Escalation recommendation: Escalate to AV supplier if "
                "hardware failure or room system configuration issues are "
                "identified.\n\n"
                "Preventative action: Add meeting room checks to the weekly "
                "preventative maintenance schedule."
            ),
        }

        base_recommendation = recommendations.get(
            self.category,
            "No recommendation available for this category.",
        )

        priority_note = (
            f"\n\nPriority assessment: This ticket is marked as "
            f"{self.priority}. Response urgency should follow the SLA "
            "policy and user impact level."
        )

        return base_recommendation + priority_note

    def save(self, *args, **kwargs):
        if not self.sla_due:
            self.sla_due = self.set_sla_due_date()

        self.auto_assign_agent()
        self.auto_escalate()

        if self.status == "Resolved" and not self.resolved_at:
            self.resolved_at = timezone.now()

        super().save(*args, **kwargs)

    @property
    def sla_status(self):
        if self.status == "Resolved":
            return "Completed"

        if self.sla_due and timezone.now() > self.sla_due:
            return "Breached"

        if self.should_auto_escalate():
            return "Critical"

        return "On Track"

    def __str__(self):
        return self.title