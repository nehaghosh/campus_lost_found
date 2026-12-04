from django.db import models
from django.contrib.auth.models import User
from django.db.models import Q


class Item(models.Model):
    ITEM_TYPES = [
        ('LOST', 'Lost Item'),
        ('FOUND', 'Found Item'),
    ]

    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('RECOVERED', 'Recovered'),
    ]

    CATEGORY_CHOICES = [
        ('electronics', 'Electronics & Gadgets'),
        ('id_cards', 'ID Cards & Wallets'),
        ('books', 'Books & Stationery'),
        ('keys', 'Keys'),
        ('bags', 'Bags & Backpacks'),
        ('clothing', 'Clothing & Wearables'),
        ('others', 'Other Items'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='items')
    title = models.CharField(max_length=150, verbose_name="Item Name")
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='others')
    description = models.TextField(verbose_name="Item Description")
    item_type = models.CharField(max_length=10, choices=ITEM_TYPES, default='LOST')
    location = models.CharField(max_length=200, verbose_name="Location")
    item_date = models.DateField(verbose_name="Date")
    storage_location = models.CharField(
        max_length=200, 
        blank=True, 
        null=True, 
        verbose_name="Current Storage Location",
        help_text="Where is the item currently kept? (e.g. Library Security Desk, Student Center, With Finder)"
    )
    image = models.ImageField(upload_to='items/', blank=True, null=True, verbose_name="Item Photo")
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='ACTIVE')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.get_item_type_display()}] {self.title} ({self.get_status_display()})"

    @property
    def is_lost(self):
        return self.item_type == 'LOST'

    @property
    def is_found(self):
        return self.item_type == 'FOUND'

    @property
    def is_active(self):
        return self.status == 'ACTIVE'

    @property
    def is_recovered(self):
        return self.status == 'RECOVERED'

    def can_be_claimed_by(self, user):
        """Check if an item can receive an ownership claim or found notice by the specified user"""
        if not user.is_authenticated:
            return False
        if self.user == user:
            return False  # Cannot claim or report finding own item
        if not self.is_active:
            return False  # Cannot act on recovered items
        # Check if already has a pending claim or notice
        return not self.claims.filter(claimant=user, status='PENDING').exists()

    def get_similar_items(self):
        """Find potential matching listings in the opposite direction (Lost <-> Found)"""
        opposite_type = 'FOUND' if self.is_lost else 'LOST'
        
        # Split title into keywords (length > 2)
        words = [w.strip() for w in self.title.split() if len(w.strip()) > 2]
        
        q_filter = Q(item_type=opposite_type, status='ACTIVE')
        
        # Match keywords in title or description, or same category
        keyword_filter = Q()
        for word in words:
            keyword_filter |= Q(title__icontains=word) | Q(description__icontains=word)
            
        if keyword_filter:
            matches = Item.objects.filter(q_filter & (keyword_filter | Q(category=self.category))).exclude(pk=self.pk).distinct()[:4]
        else:
            matches = Item.objects.filter(q_filter, category=self.category).exclude(pk=self.pk)[:4]
            
        return matches


class Claim(models.Model):
    CLAIM_TYPE_CHOICES = [
        ('OWNERSHIP', 'Ownership Claim (This is Mine)'),
        ('FOUND_NOTICE', 'Found Item Notice (I Found This Item)'),
    ]

    STATUS_CHOICES = [
        ('PENDING', 'Pending Review'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
    ]

    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='claims')
    claimant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='claims_made')
    claim_type = models.CharField(
        max_length=20, 
        choices=CLAIM_TYPE_CHOICES, 
        default='OWNERSHIP',
        help_text="OWNERSHIP = Claiming a found item; FOUND_NOTICE = Reporting that you found a lost item"
    )
    proof_description = models.TextField(
        verbose_name="Details / Description",
        help_text="For ownership claims: distinctive marks, wallpaper, serial no. For found notices: where found & condition."
    )
    storage_location = models.CharField(
        max_length=200, 
        blank=True, 
        null=True, 
        verbose_name="Storage / Handover Location",
        help_text="Where is the found item currently kept? (e.g. Security Desk, With finder)"
    )
    proof_image = models.ImageField(
        upload_to='claim_proofs/', 
        blank=True, 
        null=True, 
        verbose_name="Photo (Optional)",
        help_text="Photo of the found item or proof of ownership"
    )
    contact_phone = models.CharField(
        max_length=20, 
        verbose_name="Contact Phone Number",
        help_text="Phone number for handover coordination."
    )
    contact_email = models.EmailField(
        blank=True, 
        null=True,
        verbose_name="Contact Email",
        help_text="Email for handover coordination."
    )
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='PENDING')
    rejection_reason = models.TextField(blank=True, null=True, verbose_name="Note")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_claim_type_display()} on '{self.item.title}' by {self.claimant.username} [{self.get_status_display()}]"
