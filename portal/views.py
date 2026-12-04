from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .models import Item, Claim
from .forms import (
    UserRegisterForm, 
    UserLoginForm, 
    LostItemForm, 
    FoundItemForm, 
    ClaimSubmissionForm,
    FoundNoticeForm
)


# ==============================
# Authentication Views
# ==============================

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            login(request, user)
            messages.success(request, f"Welcome to Campus Lost & Found, {user.first_name or user.username}! Your account is ready.")
            return redirect('dashboard')
        else:
            messages.error(request, "Please check the form for errors.")
    else:
        form = UserRegisterForm()
        
    return render(request, 'portal/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            next_url = request.POST.get('next') or request.GET.get('next')
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = UserLoginForm()

    return render(request, 'portal/login.html', {'form': form})


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


# ==============================
# Dashboard / Home View
# ==============================

@login_required
def dashboard_view(request):
    # Metrics
    total_active_lost = Item.objects.filter(item_type='LOST', status='ACTIVE').count()
    total_active_found = Item.objects.filter(item_type='FOUND', status='ACTIVE').count()
    total_recovered = Item.objects.filter(status='RECOVERED').count()
    
    # User specific counts
    my_active_reports = Item.objects.filter(user=request.user, status='ACTIVE').count()
    my_claims_count = Claim.objects.filter(claimant=request.user).count()
    incoming_pending_claims = Claim.objects.filter(item__user=request.user, status='PENDING').count()
    
    # Recently reported items (latest 6)
    recent_items = Item.objects.select_related('user').all()[:6]

    context = {
        'total_active_lost': total_active_lost,
        'total_active_found': total_active_found,
        'total_recovered': total_recovered,
        'my_active_reports': my_active_reports,
        'my_claims_count': my_claims_count,
        'incoming_pending_claims': incoming_pending_claims,
        'recent_items': recent_items,
    }
    return render(request, 'portal/dashboard.html', context)


# ==============================
# Item Reporting Views
# ==============================

@login_required
def report_lost_view(request):
    if request.method == 'POST':
        form = LostItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.user = request.user
            item.item_type = 'LOST'
            item.status = 'ACTIVE'
            item.save()
            messages.success(request, f"Lost report for '{item.title}' has been posted. We'll alert you if someone finds it.")
            return redirect('item_detail', pk=item.pk)
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = LostItemForm(initial={'item_date': timezone.localdate()})
        
    return render(request, 'portal/report_lost.html', {'form': form})


@login_required
def report_found_view(request):
    if request.method == 'POST':
        form = FoundItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.user = request.user
            item.item_type = 'FOUND'
            item.status = 'ACTIVE'
            item.save()
            messages.success(request, f"Found report for '{item.title}' is live. Thank you for reporting!")
            return redirect('item_detail', pk=item.pk)
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = FoundItemForm(initial={'item_date': timezone.localdate()})
        
    return render(request, 'portal/report_found.html', {'form': form})


# ==============================
# Browse, Search & Filter Views
# ==============================

@login_required
def browse_items_view(request):
    items_qs = Item.objects.select_related('user').all()

    search_query = request.GET.get('q', '').strip()
    category_filter = request.GET.get('category', '').strip()
    type_filter = request.GET.get('type', 'ALL').strip().upper()
    status_filter = request.GET.get('status', 'ACTIVE').strip().upper()

    if search_query:
        items_qs = items_qs.filter(title__icontains=search_query)

    if category_filter and category_filter != 'ALL':
        items_qs = items_qs.filter(category=category_filter)

    if type_filter in ['LOST', 'FOUND']:
        items_qs = items_qs.filter(item_type=type_filter)

    if status_filter in ['ACTIVE', 'RECOVERED']:
        items_qs = items_qs.filter(status=status_filter)

    paginator = Paginator(items_qs, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = Item.CATEGORY_CHOICES

    context = {
        'items': page_obj,
        'page_obj': page_obj,
        'search_query': search_query,
        'selected_category': category_filter,
        'selected_type': type_filter,
        'selected_status': status_filter,
        'categories': categories,
        'total_results': paginator.count,
    }
    return render(request, 'portal/browse_items.html', context)


# ==============================
# Item Details & Two-Way Matching
# ==============================

def _build_item_detail_context(request, item, claim_form=None, found_notice_form=None):
    is_owner = (item.user == request.user)
    can_act = item.can_be_claimed_by(request.user)
    
    my_action = None
    if not is_owner:
        my_action = item.claims.filter(claimant=request.user).first()

    incoming_claims = None
    if is_owner:
        incoming_claims = item.claims.select_related('claimant').all()
    
    accepted_claim = item.claims.filter(status='ACCEPTED').select_related('claimant').first()
    
    show_handover = False
    if accepted_claim and (is_owner or accepted_claim.claimant == request.user):
        show_handover = True

    similar_items = item.get_similar_items()

    if can_act:
        if item.is_found and claim_form is None:
            claim_form = ClaimSubmissionForm(initial={'contact_email': request.user.email})
        elif item.is_lost and found_notice_form is None:
            found_notice_form = FoundNoticeForm(initial={'contact_email': request.user.email})

    return {
        'item': item,
        'is_owner': is_owner,
        'can_act': can_act,
        'my_action': my_action,
        'incoming_claims': incoming_claims,
        'accepted_claim': accepted_claim,
        'show_handover': show_handover,
        'similar_items': similar_items,
        'claim_form': claim_form,
        'found_notice_form': found_notice_form,
    }


@login_required
def item_detail_view(request, pk):
    item = get_object_or_404(Item.objects.select_related('user'), pk=pk)
    context = _build_item_detail_context(request, item)
    return render(request, 'portal/item_detail.html', context)


@login_required
def submit_claim_view(request, pk):
    """
    Unified submission handler:
    - If item is FOUND -> submits Ownership Claim ("This is Mine")
    - If item is LOST -> submits Found Notice ("I Found This Item")
    """
    item = get_object_or_404(Item.objects.select_related('user'), pk=pk)
    
    if not item.can_be_claimed_by(request.user):
        messages.error(request, "You cannot submit a request for this item.")
        return redirect('item_detail', pk=item.pk)

    if request.method == 'POST':
        if item.is_lost:
            form = FoundNoticeForm(request.POST, request.FILES)
            if form.is_valid():
                claim = form.save(commit=False)
                claim.item = item
                claim.claimant = request.user
                claim.claim_type = 'FOUND_NOTICE'
                claim.status = 'PENDING'
                claim.save()
                messages.success(request, f"Thank you! We notified {item.user.username} that you found their item. They will review your note.")
                return redirect('item_detail', pk=item.pk)
            else:
                messages.error(request, "Please fix the errors in your found report below.")
                context = _build_item_detail_context(request, item, found_notice_form=form)
                return render(request, 'portal/item_detail.html', context)
        else:
            form = ClaimSubmissionForm(request.POST, request.FILES)
            if form.is_valid():
                claim = form.save(commit=False)
                claim.item = item
                claim.claimant = request.user
                claim.claim_type = 'OWNERSHIP'
                claim.status = 'PENDING'
                claim.save()
                messages.success(request, "Your ownership claim has been submitted! The finder will review your proof.")
                return redirect('item_detail', pk=item.pk)
            else:
                messages.error(request, "Please fix the errors in your claim form below.")
                context = _build_item_detail_context(request, item, claim_form=form)
                return render(request, 'portal/item_detail.html', context)

    return redirect('item_detail', pk=item.pk)


# ==============================
# My Reports Management Views
# ==============================

@login_required
def my_reports_view(request):
    all_user_reports = Item.objects.filter(user=request.user)
    reports = all_user_reports.order_by('-created_at')
    
    filter_type = request.GET.get('type', 'ALL').upper()
    filter_status = request.GET.get('status', 'ALL').upper()
    
    if filter_type in ['LOST', 'FOUND']:
        reports = reports.filter(item_type=filter_type)
    if filter_status in ['ACTIVE', 'RECOVERED']:
        reports = reports.filter(status=filter_status)

    context = {
        'reports': reports,
        'selected_type': filter_type,
        'selected_status': filter_status,
        'total_reports_count': all_user_reports.count(),
        'active_count': all_user_reports.filter(status='ACTIVE').count(),
        'recovered_count': all_user_reports.filter(status='RECOVERED').count(),
    }
    return render(request, 'portal/my_reports.html', context)


@login_required
def item_edit_view(request, pk):
    item = get_object_or_404(Item, pk=pk)
    
    if item.user != request.user:
        messages.error(request, "You are not authorized to edit this report.")
        return redirect('my_reports')

    if item.is_recovered:
        messages.warning(request, "Recovered items cannot be edited.")
        return redirect('my_reports')

    FormClass = LostItemForm if item.is_lost else FoundItemForm

    if request.method == 'POST':
        form = FormClass(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, f"Report for '{item.title}' updated successfully.")
            return redirect('item_detail', pk=item.pk)
        else:
            messages.error(request, "Please correct the errors in the form.")
    else:
        form = FormClass(instance=item)

    context = {
        'form': form,
        'item': item,
    }
    return render(request, 'portal/item_edit.html', context)


@login_required
def item_delete_view(request, pk):
    item = get_object_or_404(Item, pk=pk)
    
    if item.user != request.user:
        messages.error(request, "You are not authorized to delete this report.")
        return redirect('my_reports')

    if request.method == 'POST':
        title = item.title
        item.delete()
        messages.success(request, f"Report '{title}' has been deleted.")
        return redirect('my_reports')

    return render(request, 'portal/item_confirm_delete.html', {'item': item})


@login_required
@require_POST
def mark_recovered_view(request, pk):
    """Allow an item owner to mark their own active report as recovered."""
    with transaction.atomic():
        item = get_object_or_404(Item.objects.select_for_update(), pk=pk)

        if item.user != request.user:
            messages.error(request, "You are not authorized to update this report.")
            return redirect('dashboard')

        if item.is_recovered:
            messages.info(request, "This item is already marked as recovered.")
            return redirect('item_detail', pk=item.pk)

        item.status = 'RECOVERED'
        item.save()

        item.claims.filter(status='PENDING').update(
            status='REJECTED',
            rejection_reason='The owner marked this item as recovered.'
        )

    messages.success(request, f"'{item.title}' has been marked as Recovered.")
    return redirect('item_detail', pk=item.pk)


# ==============================
# Claim Review & Decision Views
# ==============================

@login_required
def item_claims_view(request, pk):
    """View incoming claims / found notices on an item reported by the user"""
    item = get_object_or_404(Item, pk=pk)
    
    if item.user != request.user:
        messages.error(request, "You can only view requests on items you reported.")
        return redirect('dashboard')

    claims = item.claims.select_related('claimant').all()
    
    context = {
        'item': item,
        'claims': claims,
    }
    return render(request, 'portal/item_claims.html', context)


@login_required
def accept_claim_view(request, claim_id):
    if request.method != 'POST':
        claim = get_object_or_404(Claim, pk=claim_id)
        return redirect('item_claims', pk=claim.item_id)

    with transaction.atomic():
        claim = get_object_or_404(Claim.objects.select_related('item', 'claimant').select_for_update(), pk=claim_id)
        item = Item.objects.select_for_update().get(pk=claim.item_id)

        if item.user != request.user:
            messages.error(request, "You are not authorized to approve this request.")
            return redirect('dashboard')

        if item.is_recovered:
            messages.warning(request, "This item has already been marked as recovered.")
            return redirect('item_claims', pk=item.pk)

        if claim.status != 'PENDING':
            messages.warning(request, "Only pending requests can be accepted.")
            return redirect('item_claims', pk=item.pk)

        claim.status = 'ACCEPTED'
        claim.save()

        item.status = 'RECOVERED'
        item.save()

        # Reject all other pending claims on this item
        item.claims.filter(status='PENDING').exclude(pk=claim.pk).update(
            status='REJECTED',
            rejection_reason='Another request was confirmed for this item.'
        )

    if claim.claim_type == 'FOUND_NOTICE':
        messages.success(request, f"Confirmed! Item marked as Recovered. Contact {claim.claimant.username} at {claim.contact_phone} to collect your item.")
    else:
        messages.success(request, f"Claim by {claim.claimant.username} ACCEPTED! Item marked as Recovered.")
    return redirect('item_claims', pk=item.pk)


@login_required
def reject_claim_view(request, claim_id):
    if request.method != 'POST':
        claim = get_object_or_404(Claim, pk=claim_id)
        return redirect('item_claims', pk=claim.item_id)

    with transaction.atomic():
        claim = get_object_or_404(Claim.objects.select_related('item', 'claimant').select_for_update(), pk=claim_id)
        item = claim.item

        if item.user != request.user:
            messages.error(request, "You are not authorized to reject this request.")
            return redirect('dashboard')

        if claim.status != 'PENDING':
            messages.warning(request, "Only pending requests can be rejected.")
            return redirect('item_claims', pk=item.pk)

        reason = request.POST.get('rejection_reason', '').strip()
        claim.status = 'REJECTED'
        claim.rejection_reason = reason or "Details did not match."
        claim.save()

    messages.info(request, f"Request from {claim.claimant.username} has been rejected.")
    return redirect('item_claims', pk=item.pk)


# ==============================
# My Claims Views
# ==============================

@login_required
def my_claims_view(request):
    """View all claims & found notices submitted by the logged-in user"""
    claims = Claim.objects.filter(claimant=request.user).select_related('item', 'item__user').order_by('-created_at')
    
    context = {
        'claims': claims,
        'pending_count': claims.filter(status='PENDING').count(),
        'accepted_count': claims.filter(status='ACCEPTED').count(),
        'rejected_count': claims.filter(status='REJECTED').count(),
    }
    return render(request, 'portal/my_claims.html', context)
