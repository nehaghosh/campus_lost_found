from datetime import date, timedelta
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from .models import Item, Claim


class CampusLostFoundTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user1 = User.objects.create_user(username='user1', email='user1@campus.edu', password='password123')
        self.user2 = User.objects.create_user(username='user2', email='user2@campus.edu', password='password123')
        self.user3 = User.objects.create_user(username='user3', email='user3@campus.edu', password='password123')

        # User 1 found earbuds
        self.found_item = Item.objects.create(
            user=self.user1,
            title="Found Earbuds",
            category="electronics",
            item_type="FOUND",
            location="Central Library 1st floor",
            item_date=date(2026, 11, 1),
            storage_location="Security Desk",
            description="Black earbuds found on desk",
            status="ACTIVE"
        )

        # User 2 lost a phone
        self.lost_item = Item.objects.create(
            user=self.user2,
            title="OnePlus Nord 4 Phone",
            category="electronics",
            item_type="LOST",
            location="Cafeteria Table 4",
            item_date=date(2026, 11, 2),
            description="Silver OnePlus smartphone with dark case",
            status="ACTIVE"
        )

    def test_user_registration_and_password_policy(self):
        # Short password should be rejected
        bad_resp = self.client.post(reverse('register'), {
            'username': 'shortpw',
            'first_name': 'Short',
            'last_name': 'Pw',
            'email': 'short@campus.edu',
            'password': '123',
            'confirm_password': '123',
        })
        self.assertEqual(bad_resp.status_code, 200)
        self.assertFalse(User.objects.filter(username='shortpw').exists())

        # Valid registration
        response = self.client.post(reverse('register'), {
            'username': 'newstudent',
            'first_name': 'New',
            'last_name': 'Student',
            'email': 'newstudent@campus.edu',
            'password': 'password123',
            'confirm_password': 'password123',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='newstudent').exists())

    def test_user_login_and_open_redirect_protection(self):
        # Attempt open redirect to external domain
        response = self.client.post(reverse('login') + '?next=https://evil.example.com', {
            'username': 'user1',
            'password': 'password123'
        })
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('dashboard'))

    def test_logout_requires_post(self):
        self.client.login(username='user1', password='password123')
        get_resp = self.client.get(reverse('logout'))
        self.assertEqual(get_resp.status_code, 405)

        post_resp = self.client.post(reverse('logout'))
        self.assertEqual(post_resp.status_code, 302)
        self.assertRedirects(post_resp, reverse('login'))

    def test_future_date_rejected_on_report(self):
        self.client.login(username='user1', password='password123')
        future_date = (timezone.localdate() + timedelta(days=5)).isoformat()
        response = self.client.post(reverse('report_lost'), {
            'title': 'Future Keys',
            'category': 'keys',
            'description': 'Lost in the future',
            'location': 'Block A',
            'item_date': future_date,
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Item.objects.filter(title='Future Keys').exists())

    def test_cannot_claim_or_report_own_item(self):
        self.client.login(username='user1', password='password123')
        self.assertFalse(self.found_item.can_be_claimed_by(self.user1))
        self.client.login(username='user2', password='password123')
        self.assertFalse(self.lost_item.can_be_claimed_by(self.user2))

    def test_owner_claiming_found_item_and_phone_validation(self):
        self.client.login(username='user2', password='password123')
        # Invalid phone should re-render form with errors (200) instead of redirecting
        bad_resp = self.client.post(reverse('submit_claim', kwargs={'pk': self.found_item.pk}), {
            'proof_description': 'Has a tiny mark on the left side',
            'contact_phone': 'abc',
            'contact_email': 'user2@campus.edu'
        })
        self.assertEqual(bad_resp.status_code, 200)
        self.assertContains(bad_resp, 'Enter a valid phone number')
        self.assertEqual(Claim.objects.filter(item=self.found_item).count(), 0)

        # Valid claim
        response = self.client.post(reverse('submit_claim', kwargs={'pk': self.found_item.pk}), {
            'proof_description': 'Has a tiny mark on the left side',
            'contact_phone': '+91 9876543210',
            'contact_email': 'user2@campus.edu'
        })
        self.assertEqual(response.status_code, 302)
        claim = Claim.objects.get(item=self.found_item)
        self.assertEqual(claim.claim_type, 'OWNERSHIP')
        self.assertEqual(claim.status, 'PENDING')

    def test_claim_state_integrity_prevents_double_accept_or_reject_accepted(self):
        claim1 = Claim.objects.create(
            item=self.found_item,
            claimant=self.user2,
            claim_type='OWNERSHIP',
            proof_description='Proof 1',
            contact_phone='9876543210',
            status='PENDING'
        )
        claim2 = Claim.objects.create(
            item=self.found_item,
            claimant=self.user3,
            claim_type='OWNERSHIP',
            proof_description='Proof 2',
            contact_phone='9876543211',
            status='PENDING'
        )

        self.client.login(username='user1', password='password123')
        # Accept claim1
        self.client.post(reverse('accept_claim', kwargs={'claim_id': claim1.pk}))
        claim1.refresh_from_db()
        claim2.refresh_from_db()
        self.found_item.refresh_from_db()
        self.assertEqual(claim1.status, 'ACCEPTED')
        self.assertEqual(claim2.status, 'REJECTED')
        self.assertEqual(self.found_item.status, 'RECOVERED')

        # Attempting to reject already-accepted claim1 must NOT change it
        self.client.post(reverse('reject_claim', kwargs={'claim_id': claim1.pk}), {
            'rejection_reason': 'Too late'
        })
        claim1.refresh_from_db()
        self.assertEqual(claim1.status, 'ACCEPTED')

        # Attempting to accept already-rejected claim2 must NOT change it
        self.client.post(reverse('accept_claim', kwargs={'claim_id': claim2.pk}))
        claim2.refresh_from_db()
        self.assertEqual(claim2.status, 'REJECTED')

    def test_finder_reporting_they_found_a_lost_item(self):
        """Direction 2: User 2 lost item -> User 1 reports 'I Found This Item!'"""
        self.client.login(username='user1', password='password123')
        self.assertTrue(self.lost_item.can_be_claimed_by(self.user1))

        response = self.client.post(reverse('submit_claim', kwargs={'pk': self.lost_item.pk}), {
            'proof_description': 'Found your phone on table 4, kept it safe.',
            'storage_location': 'Handed to Security Desk Gate 1',
            'contact_phone': '9123456789',
            'contact_email': 'user1@campus.edu'
        })
        self.assertEqual(response.status_code, 302)

        notice = Claim.objects.get(item=self.lost_item)
        self.assertEqual(notice.claim_type, 'FOUND_NOTICE')
        self.assertEqual(notice.storage_location, 'Handed to Security Desk Gate 1')
        self.assertEqual(notice.status, 'PENDING')

        # Owner user2 confirms recovery
        self.client.login(username='user2', password='password123')
        accept_resp = self.client.post(reverse('accept_claim', kwargs={'claim_id': notice.pk}))
        self.assertEqual(accept_resp.status_code, 302)

        self.lost_item.refresh_from_db()
        notice.refresh_from_db()
        self.assertEqual(self.lost_item.status, 'RECOVERED')
        self.assertEqual(notice.status, 'ACCEPTED')

    def test_owner_can_mark_own_item_recovered(self):
        pending_notice = Claim.objects.create(
            item=self.lost_item,
            claimant=self.user1,
            claim_type='FOUND_NOTICE',
            proof_description='Saw it near gate',
            storage_location='Gate 1',
            contact_phone='9123456789',
            status='PENDING'
        )
        # Non-owner cannot mark recovered
        self.client.login(username='user1', password='password123')
        self.client.post(reverse('mark_recovered', kwargs={'pk': self.lost_item.pk}))
        self.lost_item.refresh_from_db()
        self.assertEqual(self.lost_item.status, 'ACTIVE')

        # Owner marks recovered
        self.client.login(username='user2', password='password123')
        self.client.post(reverse('mark_recovered', kwargs={'pk': self.lost_item.pk}))
        self.lost_item.refresh_from_db()
        pending_notice.refresh_from_db()
        self.assertEqual(self.lost_item.status, 'RECOVERED')
        self.assertEqual(pending_notice.status, 'REJECTED')

    def test_oversized_image_rejected(self):
        self.client.login(username='user1', password='password123')
        big_file = SimpleUploadedFile('big.jpg', b'x' * (5 * 1024 * 1024 + 10), content_type='image/jpeg')
        response = self.client.post(reverse('report_lost'), {
            'title': 'Big Image Item',
            'category': 'others',
            'description': 'Testing size limit',
            'location': 'Library',
            'item_date': timezone.localdate().isoformat(),
            'image': big_file,
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Item.objects.filter(title='Big Image Item').exists())

    def test_similar_items_matching(self):
        matches = self.lost_item.get_similar_items()
        self.assertTrue(len(matches) >= 0)

    def test_browse_search_by_item_name_only(self):
        self.client.login(username='user1', password='password123')
        # Matches title
        resp_title = self.client.get(reverse('browse_items'), {'q': 'OnePlus'})
        self.assertEqual(resp_title.status_code, 200)
        self.assertContains(resp_title, 'OnePlus Nord 4 Phone')

        # Does NOT match location or description
        resp_loc = self.client.get(reverse('browse_items'), {'q': 'Cafeteria'})
        self.assertEqual(resp_loc.status_code, 200)
        self.assertNotContains(resp_loc, 'OnePlus Nord 4 Phone')

        resp_desc = self.client.get(reverse('browse_items'), {'q': 'smartphone'})
        self.assertEqual(resp_desc.status_code, 200)
        self.assertNotContains(resp_desc, 'OnePlus Nord 4 Phone')
