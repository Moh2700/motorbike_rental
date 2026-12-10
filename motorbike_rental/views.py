
from .models import tblmotorbike, bikeuser, Booking
from .forms import MemberForm, MotorbikeForm
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic.base import TemplateView
from django.contrib import messages
from datetime import datetime
from django.contrib.auth.hashers import check_password, make_password
from django.db import IntegrityError
import logging
import django.db.models
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.db.models import Q

logger = logging.getLogger(__name__)


def logout_view(request):

	# Completely wipes out the session dictionary data instantly
	request.session.flush()
	messages.info(request, 'You have been logged out successfully.')
	# Redirect to the login page after logout
	return redirect('/motorbike_rental/go_signin')

@never_cache
def login_view(request):

    # If the user is already logged in, bypass the login page
    if 'bikeuser_id' in request.session:
        return redirect('motorbike_rental:index')

    if request.method == "POST":

        # Clear any existing session
        request.session.flush()

        # username_input = request.POST.get("username", "").strip()
        email_input = request.POST.get("email", "").strip()
        password_input = request.POST.get("password", "")

        # Accept either username or email
        # login_input = password_input or email_input

        # Check required fields
        if not email_input or not password_input:
            messages.error(
                request,
                "Please enter your username/email and password."
            )
            return redirect('/motorbike_rental/go_signin')

        # Find account by username or email
        user = bikeuser.objects.filter(
             email__iexact=email_input
        ).first()

        # Verify the hashed password
        if user and check_password(password_input, user.password):

            messages.success(
                request,
                f"Login successful: {user.first_name} {user.last_name}"
            )

            # Store user information in the session
            request.session["bikeuser_id"] = user.id
            request.session["bikeuser_username"] = user.username
            request.session["bikeuser_role"] = user.role.lower()
            request.session["bikeuser_first_name"] = user.first_name
            request.session["bikeuser_last_name"] = user.last_name

            return redirect('/motorbike_rental/go_dashboard')

        messages.error(request, "Invalid login details.")
        return redirect('/motorbike_rental/go_signin')

    return render(request, "motorbike_rental/index.html")

'''
def login_view(request):
	# If the user is already logged in, bypass the login page
	if 'bikeuser_id' in request.session:
		return redirect('motorbike_rental:index')

	if request.method == "POST":

		# Clear any existing session
		request.session.flush()

		username_input = request.POST.get("username", "").strip()
		email_input = request.POST.get("email", "").strip()
		password_input = request.POST.get("password", "").strip()

		print("========== LOGIN ATTEMPT ==========")
		print("Username:", username_input)
		print("Email:", email_input)

		try:
			# Search by username only
			user = bikeuser.objects.filter(
				#username=username_input,
				email=email_input,
				password=password_input,
			).first()

			if user:
				# Login successful  # Store session information
				print("User found in database.")
				#print(f"Login Success: Username '{username_input}' does not exist.")
				messages.error(request, f"Login Successful:for '{user.first_name} {user.last_name}' ")
				request.session["bikeuser_id"] = user.id
				request.session["bikeuser_username"] = user.username
				request.session["bikeuser_role"] = user.role.lower()
				request.session["bikeuser_first_name"] = user.first_name
				request.session["bikeuser_last_name"] = user.last_name
				return redirect('/motorbike_rental/go_dashboard')
				
			else:
				messages.error(request, "Invalid login details.")
				return redirect('/motorbike_rental/go_signin')
				

		except bikeuser.DoesNotExist:
			print(f"Login failed: Username '{username_input}' does not exist.")
			messages.error(request, "Access Denied: Username does not exist.")
		
			
	return render(request, "motorbike_rental/index.html")

'''

class IndexView(TemplateView):

    template_name = 'motorbike_rental/index.html'

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        role = self.request.session.get("bikeuser_role")
        user_id = self.request.session.get("bikeuser_id")

        # Everyone (including visitors) can see all motorbikes
        context['bikeslist'] = tblmotorbike.objects.all()

        # Only logged-in staff/admin can see all users
        if role in ["staff", "admin", "customer"]:

            active_bookings = Booking.objects.filter(
                booking_status__in=[
                    ("available"),
                    ("pending"),
                    ("approved"),
                    ("preparing"),
                    ("ready"),
                    ("active"),
                ]
            ).select_related("rentaluser")

            motorbikes = tblmotorbike.objects.all().order_by(
                "bike_make",
                "bike_model"
            ).prefetch_related(
                django.db.models.Prefetch(
                    "bookings",
                    queryset=active_bookings,
                    to_attr="current_bookings"
                )
            )

            bike_statuses = [
                ("pending", "Pending"),
                ("approved", "Approved"),
                ("preparing", "Preparing"),
                ("ready", "Ready"),
                ("active", "Active"),
            ]

            context = {
                "bike_statuses": bike_statuses,
                "booking": active_bookings,
                "bikeslist": motorbikes,
            }
            #context['userlist'] = bikeuser.objects.all()
            #return render("motorbike_rental/index.html", context)
            context['visitor'] = True

        # Logged-in customer sees only their own details
        elif user_id:
            context['userlist'] = bikeuser.objects.filter(id=user_id)
            context['visitor'] = False

        # Visitor (not logged in)
        else:
            context['userlist'] = bikeuser.objects.none()
            #context['visitor'] = True
            #print("Visitor detected: No user session found.", context)

        return context

def show_booking_details(request, booking_id):

	booking = get_object_or_404(
		Booking,
		id=booking_id
	)

	# Find current stage position
	current_index = 0

	stages = [
		("pending", "Pending"),
		("approved", "Approved"),
		("preparing", "Preparing Bike"),
		("ready", "Ready for Collection"),
		("active", "Active Hire"),
		("completed", "Completed"),
		("rejected", "Rejected"),
		("cancelled", "Cancelled"),
	]
	
	for i, (status, _) in enumerate(stages):
	
		if status == booking.booking_status:
			current_index = i
			break

	# Available actions depending on current status
	actions = {
		"pending": [
			("approved", "Approve Booking"),
			("rejected", "Reject Booking"),
		],
   
		"approved": [
			("preparing", "Start Preparing Bike"),
		],

		"preparing": [
			("ready", "Bike Ready for Collection"),
		],

		"ready": [
			("active", "Confirm Customer Collection"),
		],

		"active": [
			("completed", "Complete Hire"),
		],

		"completed": [],

		"rejected": [],

		"cancelled": [],
	}


	# Update booking status
	if request.method == "POST":

		new_status = request.POST.get("next_status")

		available_statuses = [
			status[0]
			for status in actions.get(
				booking.booking_status,
				[]
			)
		]

		if new_status in available_statuses:
			old_status = booking.booking_status
			booking.booking_status = new_status
			booking.save()

			print(
				f"Booking {booking.id} changed "
				f"from {old_status} to {new_status}"
			)

			messages.success(
				request,
				"Booking status updated successfully."
			)

		else:
			messages.error(
				request,
				"Invalid booking status change."
			)

		return redirect(
			"motorbike_rental:show_booking_details",
			booking_id=booking.id
		)

	print("Booking ID:", booking.id)
	print("Booking Status:", repr(booking.booking_status))
	print("Available action keys:", list(actions.keys()))

	next_actions = actions.get(
		booking.booking_status,
		[]
	)


	print("Booking Status:", booking.booking_status)
	print("Next Actions:", next_actions)

	return render(
		request,
		"motorbike_rental/index.html",
		{
			"user": booking.rentaluser,
			"booking": booking,
			"motorbike": booking.motorbike,
			"show_motorbikebooking": True,
			"errormsg": False,
			"stages": booking.STATUS_CHOICES,
			"current_index": current_index,
			"actions": next_actions
		}
	)

def delete_booking(request, booking_id):
	booking = get_object_or_404(Booking, id=booking_id)

	if request.method == "POST":
		booking.delete()
		messages.success(
			request,
			f"Booking Reference: {booking.booking_reference} for "
			f"MotorBike: {booking.motorbike.bike_model} {booking.motorbike.bike_make} "           
			f"has been deleted successfully."
		)
		return redirect('/motorbike_rental/go_dashboard') 

	return redirect('motorbike_rental:index')

def all_bookings(request):
	bookings = Booking.objects.select_related(
		"rentaluser",
		"motorbike"
	).all().order_by("-booking_date")

	context = {
		"bookings": bookings,
		"show_allmotorbikebookings": True
	}
	return render(
			request,
			"motorbike_rental/index.html",
			context
	)

def jsvalidation(request):
	return render(request, "motorbike_rental/eslint-report.html")

def motorbike_detail(request, bike_id):
	#motorbike = get_object_or_404(tblmotorbike, id=bike_id)
	booking = (
		Booking.objects.select_related(
			"rentaluser",
			"motorbike"
		)
		.filter(motorbike_id=bike_id)
		.order_by("-booking_date")
		.first()
	)
	
	if booking is None:
		messages.warning(request, "There are no booking records for this motorbike.")

		context = {
			"booking": None,
			"show_motorbikebooking": True,
		}
		return render(
				request,
				"motorbike_rental/index.html",
				context
			)
	context = {
		   "motorbike": booking.motorbike,
		   "booking": booking,
		   "user": booking.rentaluser,
		   "show_motorbikebooking": True
		}
	
	return render(request, "motorbike_rental/index.html", context)
	 
def delete_bikeuser(request, user_id):
	# 1. Fetch the user row or throw a 404 page if they don't exist
	user = get_object_or_404(bikeuser, id=user_id)
	# 2. Check if the deletion request is submitted via POST
	if request.method == "POST":
		username = user.username  # Store before deleting

		user.delete()  # Removes the row from your database completely
		# Send success message
		messages.success(
			request,
			f"User '{username} ({user.first_name} "
			f"{user.last_name})' has been deleted successfully."
			
		)

		context = {
			"Motorbike_Users": True
		}

		# 3. Redirect back to your home page layout using your namespace
		# return render(request, "motorbike_rental/index.html", context)
		return redirect('/motorbike_rental/go_dashboard') 

	
# 4. Fallback safeguard: If a user tries to access this URL
	# directly via GET, redirect them home without doing anything.
	return redirect('motorbike_rental:index')

def edit_bikeuser(request, user_id):
	user = get_object_or_404(bikeuser, id=user_id)
	users = bikeuser.objects.all().order_by("first_name", "last_name")
	err = False
	
	if request.method == "POST":
		form = MemberForm(request.POST, instance=user)

		if form.is_valid():
			user = form.save(commit=False)
			user.role = request.POST.get("role").lower()
			user.save()

			# 1. Tell index page to open Motorbike Users section
			request.session["MotorbikeUsers"] = True

			# 2. Add the success message (Django safely holds this in the session cache)
			messages.success(
				request,
				f"User '{user.first_name} {user.last_name}' has been updated successfully."
			)
			
			
			return redirect('/motorbike_rental/go_dashboard') 
		 
		else:
			print("Form Validation Errors:", form.errors)
			return redirect('/motorbike_rental/go_dashboard')  

	else:
		# GET request (Opening the edit form)
		form = MemberForm(instance=user)
		request.session["MotorbikeUsers"] = True
	
	return render(request, "motorbike_rental/index.html", {
		"form": form,
		"errormsg": err,
		"user": user,
		"userlist": users,
		"MotorbikeUsers": True
	})

def booking_history_view(request):
	# Query Booking and follow the foreign keys to pull User AND Motorbike data instantly
	bookings = Booking.objects.select_related('user', 'motorbike').all()
	
	# Optional: Filter for only 'confirmed' bookings
	# bookings = bookings.filter(status='confirmed')
	
	return render(request, 'bookings/list.html', {'bookings': bookings})

def my_bookings(request):

	user_id = request.session["bikeuser_id"]

	bookings = Booking.objects.filter(
		rentaluser_id=user_id
	).select_related("motorbike")

	context = {
		"bookings": bookings
	}

	return render(request, "customer/my_bookings.html", context)

def get_booking_details(request, bike_id):

	booking = get_object_or_404(
		Booking.objects.select_related(
			"rentaluser",
			"motorbike"
		),
		motorbike_id=bike_id,
		booking_status__in=[
			"Pending",
			"Approved",
			"Confirmed",
			"Ready",
			"Active"
		]
	)

	return render(request, 'motorbike_rental:index.html', {"booking": booking})

def booking_details(request, bike_id):

	user_id = request.session.get("bikeuser_id")

	if not user_id:
		return redirect("motorbike_rental:index.html")

	user = get_object_or_404(bikeuser, id=user_id)

	booking = get_object_or_404(
		Booking.objects.select_related("motorbike"),
		rentaluser_id=user_id,
		motorbike_id=bike_id
	)


	# Booking stages
	stages = [
		("REQUESTED", "Requested"),
		("Pending", "PENDING"),
		("APPROVED", "Approved"),
		("PREPARING", "Preparing Bike"),
		("READY", "Ready for Collection"),
		("ACTIVE", "Active Hire"),
		("COMPLETED", "Completed"),
	]

	# Find current stage position
	current_index = 0

	for i, (status, _) in enumerate(stages):

		if status == booking.booking_status:
			current_index = i
			break


	# Available actions
	actions = {

		"pending": [
			("approved", "Approve Booking"),
			("rejected", "Reject Booking")
		],

		"approved": [
			("preparing", "Start Preparing Bike")
		],

		"preparing": [
			("ready", "Bike Ready for Collection")
		],

		"ready": [
			("active", "Confirm Collection")
		],

		"active": [
			("completed", "Complete Hire")
		],

		"completed": []
	}
  
	# Get actions AFTER status update
	next_actions = actions.get(
	   booking.booking_status,
	   []
	)

	context = {
			"user": user,
			"booking": booking,
			"motorbike": booking.motorbike,
			"show_motorbikebooking": True,
			"stages": booking.STATUS_CHOICES,
			"current_index": current_index,
			"actions": next_actions
		}
	#print("Current Status:", booking.booking_status)
	print("Actions:", next_actions) 
	
	#print(request.POST)
	#print(request.POST.get("booking_status"))
	#print(request.POST.get("notes")) 
	#print("STATUS:", booking.STATUS_CHOICES)    
	
	return render(request, "motorbike_rental/index.html", context)  
	
def users_by_role(request, role):
	users = bikeuser.objects.filter(role__iexact=role)

	context = {
		"AllUsers": True,
		"userlist": users,
		"role": role.title()
	}
	return render(
		request,
		"motorbike_rental/index.html",
		context
	)    

def manage_users(request):

    users = bikeuser.objects.all().order_by("first_name", "last_name")

    role = request.session.get("bikeuser_role", "").lower()

    if role in ["staff", "admin"]:

        context = {
            "userlist": users,
            "MotorbikeUsers": True,
        }

        return render(
            request,
            "motorbike_rental/index.html",
            context
        )

    else:
        return redirect("motorbike_rental:index")

def user_list(request):
	users = bikeuser.objects.all().order_by("first_name", "last_name")
	role = request.session.get("bikeuser_role")
	user_id = request.session.get("bikeuser_id")

	context = {
		"AllUsers": True,
		"userlist": users,
		"MotorbikeUsers": False,
	}

	if role in ["staff", "admin"]:
		# Fetch all users from the database
		context['userlist'] = bikeuser.objects.all()
		# Fetch all motorbikes from the database
		context['bikeslist'] = tblmotorbike.objects.all()
	else:
		context['bikeslist'] = tblmotorbike.objects.filter(id=user_id)
		context['userlist'] = bikeuser.objects.filter(id=user_id)

	return render(
		request,
		"motorbike_rental/index.html",
		context
	)    

def index(request):
	context = {
			"AllMotorbikes": True,
			"visitor": False,
			"bikeslist": tblmotorbike.objects.all(),
	}
	return render(request, "motorbike_rental/index.html", context)

def go_signin(request):
	context = {
			"UserSignin": True 
	}
	return render(request, "motorbike_rental/index.html", context)

def go_registration(request):
	context = {
			"UserRegistration": True 
	}
	return render(request, "motorbike_rental/index.html", context)

def go_dashboard(request):
	context = {
			"visitor": False 
	}
	return render(request, "motorbike_rental/index.html", context)

def motorbike_list(request): 
	active_bookings = Booking.objects.filter(
		booking_status__in=[
			"pending",
			"approved",
			"preparing",
			"ready",
			"active",
		]
	).select_related("rentaluser")

	'''
	for booking in active_bookings:

		print(booking.id)
		print(booking.motorbike.id)
		print(booking.booking_status)
		print(booking.pickup_date)
		print(booking.return_date)
		print(booking.rentaluser.first_name)
		print(booking.rentaluser.last_name)
	'''

	bike_users = bikeuser.objects.all().order_by("first_name", "last_name")
	motorbikes = tblmotorbike.objects.all().order_by(
		"bike_make",
		"bike_model"
	).prefetch_related(
		django.db.models.Prefetch(
		   "bookings",
			queryset=active_bookings,
			to_attr="current_bookings"
		)
	)

	context = {
		"AllMotorbikes": True,
		"visitor": False,
		"booking": active_bookings,
		"bikeslist": motorbikes,
		"bike_users": bike_users,  # <-- Added for the dropdown
	}

	return render(
		request,
		"motorbike_rental/index.html",
		context
	)

def get_user_profile(request):
	bikeuser_id = request.session.get("bikeuser_id")
	loggeduser = bikeuser.objects.get(id=bikeuser_id)
	if not bikeuser_id:
		error_message = "You must be logged in to view your profile."
		messages.error(request, error_message)
		
	try:
		loggeduser = bikeuser.objects.get(id=bikeuser_id)
	except bikeuser.DoesNotExist:
		error_message = "Users not found."
		messages.error(request, error_message)

	context = {
		"user": loggeduser,
		"MotorbikeUsers": True
	}
	print("User Profile Context:", context)  # Debugging line 
	return render(request, "motorbike_rental/index.html", context)

def get_bikeuser_details(request, user_id):

    user = get_object_or_404(bikeuser, id=user_id)

    data = {
        "first_name": user.first_name,
        "last_name": user.last_name,
        "role": user.role,
        "email": user.email,
        "phone_number": user.phone_number,
        "driving_licence_number": user.driving_licence_number,
        "address": user.address,
        "username": user.username,
        "birthdate": user.date_of_birth,
    }

    return JsonResponse(data)

def get_user_details(request):

	user_id = request.session.get("bikeuser_id")
	if not user_id:
		return JsonResponse({"error": "User not logged in"}, status=401)

	user = get_object_or_404(bikeuser, id=user_id)
	return JsonResponse({
		"first_name": user.first_name,
		"last_name": user.last_name,
		"full_name": f"{user.first_name} {user.last_name}",
		"email": user.email,
		"phone": user.phone_number,
		"licence": user.driving_licence_number,
		"address": user.address,
	})


def hire_motorbike(request, bike_id):

    bike = get_object_or_404(tblmotorbike, id=bike_id)

    today = timezone.localdate()

    # Only process POST requests
    if request.method != "POST":
        return render(
            request,
            'motorbike_rental/index.html',
            {
                'bike': bike,
                'today': today
            }
        )

    # Get booking dates
    datepickup = request.POST.get("pickup_date", "").strip()
    datereturn = request.POST.get("return_date", "").strip()

    # Check that both dates have been supplied
    if not datepickup or not datereturn:

        messages.error(
            request,
            "Please select both pickup and return dates."
        )

        return render(
            request,
            'motorbike_rental/index.html',
            {
                'bike': bike,
                'today': today
            }
        )

    # Convert and validate dates
    try:

        pickup_date = datetime.strptime(
            datepickup, "%Y-%m-%d"
        ).date()

        return_date = datetime.strptime(
            datereturn, "%Y-%m-%d"
        ).date()

    except (ValueError, TypeError):

        messages.error(
            request,
            "Invalid booking dates. Please check your dates and try again."
        )

        return render(
            request,
            'motorbike_rental/index.html',
            {
                'bike': bike,
                'today': today
            }
        )

    # Check pickup date is not in the past
    if pickup_date < today:

        messages.error(
            request,
            "Pickup date cannot be in the past. Please select a valid date."
        )

        return render(
            request,
            'motorbike_rental/index.html',
            {
                'bike': bike,
                'today': today
            }
        )

    # Check return date is after pickup date
    if return_date <= pickup_date:

        messages.error(
            request,
            "Return date must be after the pickup date. Please select a valid date."
        )

        return render(
            request,
            'motorbike_rental/index.html',
            {
                'bike': bike,
                'today': today
            }
        )

    # Check whether this motorbike is already booked
    # for the selected rental period
    unavailable_statuses = [
        "pending",
        "approved",
        "preparing",
        "ready",
        "active",
    ]

    existing_booking = Booking.objects.filter(
        motorbike=bike,
        booking_status__in=unavailable_statuses,
        pickup_date__lt=return_date,
        return_date__gt=pickup_date
    ).exists()

    if existing_booking:

        messages.error(
            request,
            "Sorry! This motorbike is already booked "
            "for some or all of your selected dates. "
            "Please choose different dates."
        )

        return render(
            request,
            'motorbike_rental/index.html',
            {
                'bike': bike,
                'today': today
            }
        )

    # Check customer login
    bikeuser_id = request.session.get('bikeuser_id')

    if not bikeuser_id:

        messages.error(
            request,
            "Please log in to finalize your rental booking."
        )

        return redirect('/motorbike_rental/go_dashboard')

    rentaluser = get_object_or_404(
        bikeuser,
        id=bikeuser_id
    )

    # Check that a daily rental rate exists
    if bike.bike_daily_rate is None:

        messages.error(
            request,
            "The rental price for this motorbike is currently unavailable."
        )

        return render(
            request,
            'motorbike_rental/index.html',
            {
                'bike': bike,
                'today': today
            }
        )

    # Calculate rental duration
    calculated_days = (
        return_date - pickup_date
    ).days

    # Calculate rental price
    calculated_price = (
        calculated_days * bike.bike_daily_rate
    )

    # Create booking
    Booking.objects.create(
        rentaluser=rentaluser,
        motorbike=bike,
        pickup_date=pickup_date,
        return_date=return_date,
        total_days=calculated_days,
        total_price=calculated_price,
        booking_status="pending",
        hiring_status="request"
    )

    messages.success(
        request,
        f"Successfully requested rental for "
        f"{bike.bike_make} {bike.bike_model}!"
    )

    return redirect('/motorbike_rental/go_dashboard')


'''
def hire_motorbike(request, bike_id):

	bike = get_object_or_404(tblmotorbike, id=bike_id)

	today = timezone.localdate()
	
	datepickup = request.POST.get("pickup_date")
	datereturn = request.POST.get("return_date")

	# Convert strings into date objects
	pickup_date = datetime.strptime(
		datepickup, "%Y-%m-%d"
	).date()

	

	if  pickup_date < today:
		messages.error(
			request,
			"Pickup date cannot be in the past. Please select a valid date."
		)
		return render(
			request,
			'motorbike_rental/index.html',
			{
				'bike': bike,
				'today': today
			}
		)

	datereturn = request.POST.get("return_date")

	return_date = datetime.strptime(
			datereturn, "%Y-%m-%d"
		).date()

	if return_date <= pickup_date :
		messages.error(
			request,
			"Return date must be after the pickup date. Please select a valid date."
		)
		return render(
			request,
			'motorbike_rental/index.html',
			{
				'bike': bike,
				'today': today
			}
		)
	
	# Check whether this motorbike is already booked
	# for the selected rental period.

	unavailable_statuses = [
		"pending",
		"approved",
		"preparing",
		"ready",
		"active",
	]

	existing_booking = Booking.objects.filter(
		motorbike=bike,
		booking_status__in=unavailable_statuses,
		pickup_date__lt=return_date,
		return_date__gt=pickup_date
	).exists()


	if existing_booking:

		messages.error(
			request,
			"Sorry! This motorbike is already booked "
			"for some or all of your selected dates. "
			"Please choose different dates."
		)

		return render(
			request,
			'motorbike_rental/index.html',
			{
				'bike': bike,
				'today': today
			}
		)


	
	# Check customer login
	bikeuser_id = request.session.get('bikeuser_id')

	if not bikeuser_id:
		messages.error(
			request,
			"Please log in to finalize your rental booking."
		)
		#return redirect('login')
		return redirect('/motorbike_rental/go_dashboard')

	rentaluser = get_object_or_404(
		bikeuser,
		id=bikeuser_id
	)

	if request.method == "POST":

		try:
			# Get booking dates
			# datepickup = request.POST.get("pickup_date")
			# datereturn = request.POST.get("return_date")

			# Validate and convert dates
			pickup_date = datetime.strptime(
				datepickup, "%Y-%m-%d"
			).date()

			return_date = datetime.strptime(
				datereturn, "%Y-%m-%d"
			).date()

			# Calculate rental duration
			calculated_days = (
				return_date - pickup_date
			).days

			if calculated_days <= 0:

				messages.error(
					request,
					"Return date must be after the pickup date."
				)

				return render(
					request,
					'motorbike_rental/index.html',
					{
						'bike': bike,
						'today': today
					}
				)

			# Calculate rental cost using database rate
			calculated_price = (
				calculated_days * bike.bike_daily_rate
			)

			# Create booking
			Booking.objects.create(
				rentaluser=rentaluser,
				motorbike=bike,
				pickup_date=pickup_date,
				return_date=return_date,
				total_days=calculated_days,
				total_price=calculated_price,
				booking_status="pending",
				hiring_status="request"
			)

			messages.success(
				request,
				f"Successfully requested rental for {bike.bike_make} {bike.bike_model}!"
			)

			return redirect('/motorbike_rental/go_dashboard')

		except (ValueError, TypeError):
			messages.error(
				request,
				"Invalid booking dates. Please check your dates and try again."
			)

			return render(
				request,
				'motorbike_rental/index.html',
				{
					'bike': bike,
					'today': today
				}
			)

	return render(
		request,
		'motorbike_rental/index.html',
		{
			'bike': bike,
			'today': today
		}
	)
'''

def add_bikeuser(request):
	context = {
		"MotorbikeUsers": True
	}

	if request.method == "POST":
		first_name = request.POST.get('first_name')
		last_name = request.POST.get('last_name')
		email = request.POST.get('email')
		address = request.POST.get('address')
		username = request.POST.get('username')
		password = request.POST.get('password')
		phone_number = request.POST.get('phone_number')
		date_of_birth = request.POST.get('date_of_birth')
		driving_licence_number = request.POST.get('driving_licence_number')
		role = request.POST.get('role')

		try:
			if bikeuser.objects.filter(
				username=username,
				email=email,
				password=password,
			).exists():
				messages.warning(request, "Username already exists.")
				return render(request, "motorbike_rental/index.html", context=context)

			user, created = bikeuser.objects.get_or_create(
				username=username,
				email=email,
				address=address,
				password=password,
				first_name=first_name,
				last_name=last_name,
				phone_number=phone_number,
				date_of_birth=date_of_birth,
				driving_licence_number=driving_licence_number,
				role=role
			)

			if created:
				messages.success(
					request,
					(
						f"User '{user.username} ({user.first_name} "
						f"{user.last_name})' has been added "
						"successfully."
					),
					   
				)
				return redirect('/motorbike_rental/go_dashboard')  
			
			else:
				messages.warning(
					request,
					"User already exists!"
				)
				return redirect('/motorbike_rental/go_dashboard')  
			
		except Exception as e:
			messages.error(
				request,
				f"Registration failed: {str(e)}"
			)
			return redirect('/motorbike_rental/go_dashboard')  
			 
def add_motorbike(request):

	if request.method == 'POST':
		# Use .get() to safely fall back to None or an empty string if a field is empty
		bike_make = request.POST.get('bike_make')
		bike_model = request.POST.get('bike_model')
		bike_plate_number = request.POST.get('bike_plate_number')
		bike_year = request.POST.get('bike_year')
		bike_imgsrc = request.POST.get('bike_imgsrc')
		bike_status = request.POST.get('bike_status')
		bike_daily_rate = request.POST.get('bike_daily_rate')

	# Basic validation check to prevent empty database rows
		if bike_make and bike_model and bike_plate_number:
			
			# Optional but recommended: Cast numeric fields if your model requires it
			# try:
			#     bike_year = int(bike_year) if bike_year else None
			#     bike_daily_rate = float(bike_daily_rate) if bike_daily_rate else 0.0
			# except ValueError:
			#     messages.error(request, "Invalid number format for year or rate.")
			#     return render(request, 'motorbike_rental/index.html')


			tblmotorbike.objects.get_or_create(
				bike_make=bike_make,
				bike_model=bike_model,
				bike_plate_number=bike_plate_number,
				bike_year=bike_year,
				bike_imgsrc=bike_imgsrc,
				bike_status=bike_status,
				bike_daily_rate=bike_daily_rate
			)
			# Optional: Add a success message for the user
			messages.success(request, "Motorbike added successfully!")
			
			# Redirect using the URL pattern NAME 'index' from your urls.py
			return render(request, 'motorbike_rental/index.html')
		else:
			# Handle validation failure
			messages.error(request, "Required fields are missing.")   

		# Redirect using the URL pattern NAME 'index' from your urls.py
		return render(request, 'motorbike_rental/index.html')
	
	return render(request, 'motorbike_rental/index.html')

def edit_motorbike(request, bike_id):
	bike = get_object_or_404(tblmotorbike, id=bike_id)

	if request.method == "POST":
		form = MotorbikeForm(request.POST, instance=bike)
		print(request.POST) 
		if form.is_valid():
			form.save()
			# CRUCIAL FIX: Redirect after saving data
			return redirect('motorbike_rental:index')
	else:
		form = MotorbikeForm(instance=bike)

	return render(request, 'motorbike_rental/index.html', {'form': form})

def delete_motorbike(request, bike_id):

	bike = get_object_or_404(tblmotorbike, id=bike_id)

	if request.method == 'POST':
		# Change this to your actual field name
		bike_name = f"{bike.bike_make} {bike.bike_model}"

		bike.delete()
		messages.success(
			request,
			f"Motorbike '{bike_name}' has been deleted successfully."
		)
		return redirect('/motorbike_rental/go_dashboard')     
	#return redirect('motorbike_rental:index')

def registeruser(request):

    if request.method != 'POST':
        return render(request, 'motorbike_rental/index.html')

    form_data = request.POST

    password = form_data.get('userpassword', '')
    if not password:
        messages.warning(request, "Please enter a password.")
        return render(
            request,
            'motorbike_rental/index.html',
            {'form_data': form_data}
    )
    username = form_data.get('username', '').strip()
    # 1. Check that username has been supplied
    if not username:
        messages.warning(request, "Please enter a username.")
        return render(
            request,
            'motorbike_rental/index.html',
            {'form_data': form_data}
        )

    # 2. Check for an existing username (case-insensitive)
    if bikeuser.objects.filter(username__iexact=username).exists():
        messages.warning(
            request,
            "This username already exists. Please choose another."
        )
        return render(
            request,
            'motorbike_rental/index.html',
            {'form_data': form_data}
        )

    # 3. Retrieve registration details
    first_name = form_data.get('first_name', '').strip()
    last_name = form_data.get('last_name', '').strip()
    email = form_data.get('email', '').strip()
    address = form_data.get('address', '').strip()
    
    phone_number = form_data.get('phone_number', '').strip()
    date_of_birth = form_data.get('date_of_birth') or None
    driving_licence_number = form_data.get(
        'driving_licence_number', ''
    ).strip()

    try:
        # 4. Create the customer
        bikeuser.objects.create(
            first_name=first_name,
            last_name=last_name,
            email=email,
            address=address,
            username=username,
            password=make_password(password),
            phone_number=phone_number,
            date_of_birth=date_of_birth,
            driving_licence_number=driving_licence_number,
            role='customer'
        )

        messages.success(
            request,
            "User registered successfully!"
        )

        return redirect('/motorbike_rental/go_dashboard')

    except IntegrityError:
        # Handles a possible duplicate created by another request
        messages.warning(
            request,
            "This username already exists. Please choose another."
        )

        return render(
            request,
            'motorbike_rental/index.html',
            {'form_data': form_data}
        )

    except Exception:
        logger.exception("Customer registration failed.")

        messages.error(
            request,
            "Registration failed. Please try again."
        )

        return render(
            request,
            'motorbike_rental/index.html',
            {'form_data': form_data}
        )


'''
def registeruser(request):

	username = request.POST.get('username', '').strip()

	if bikeuser.objects.filter(username__iexact=username).exists():
		messages.warning(
			request,
			"This username already exists. Please choose another."
		)

		return render(
			request,
			'motorbike_rental/index.html',
			{'form_data': request.POST}
		)

	if request.method == 'POST':
		form_data = request.POST 
		first_name = request.POST.get('first_name')
		last_name = request.POST.get('last_name')
		email = request.POST.get('email')
		address = request.POST.get('address')
		username = request.POST.get('username')	
		password = request.POST.get('userpassword')
		phone_number = request.POST.get('phone_number')
		date_of_birth = request.POST.get('date_of_birth')
		driving_licence_number = request.POST.get('driving_licence_number')
		role = request.POST.get('role')

		try:
			user, created = bikeuser.objects.get_or_create(
				username=username,
				email=email,
				address=address,
				password=password,
				first_name=first_name,
				last_name=last_name,
				phone_number=phone_number,
				date_of_birth=date_of_birth,
				driving_licence_number=driving_licence_number,
				role=role
			)

			if created:
				messages.success(
					request,
					"User registered successfully!"
				)
				# 2. Redirect to your motorbike rental URL path
				return redirect('/motorbike_rental/go_dashboard') 
			else:
				messages.warning(
					request,
					"User already exists!"
				)
				return render(request, 'motorbike_rental/index.html', {'form_data': form_data})

		except Exception as e:

			# Option A: Simple print to your terminal console
			print("FAILED DATA:", request.POST) 
	
			# Option B: Professional logging (Recommended)
			logger.error(f"Registration failed: {str(e)}. Data submitted: {request.POST.dict()}")
			
			messages.error(
				request,
				f"Registration failed: {str(e)}"
			)
			return render(request, 'motorbike_rental/index.html', {'form_data': form_data})

	return render(request, 'motorbike_rental/index.html')
'''