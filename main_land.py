import psycopg2
from psycopg2.extras import RealDictCursor
from db_config import get_db_connection
from Gpsconverter import geo_converter
from update import update_details
from Auto_email import send_email
import pwinput
import random
import time
import sys

def separator():
    print("-" * 112)

# SIGN UP
def land_Register():
    conn = get_db_connection()
    cur = conn.cursor()
    
    print("REGISTER YOUR ACCOUNT...")
    
    while True:
        cmail=input("Enter your Email:")
        b = cmail[-10:] #slicing for '@gmail.com'
        if b == "@gmail.com" and cmail.islower():
            Gmail = cmail
            break
        else:
            print("Invalid format, Try again")
    
    # Password checking
    while True:
        print("Password must be exactly 7 characters.")
        p = pwinput.pwinput(prompt='Enter password: ', mask='*')
        if len(p) != 7:
            print("Password is invalid, must be exactly 7 characters. Try again.")
            continue
        re_enter = pwinput.pwinput(prompt='Re-Enter password: ', mask='*')
        if p != re_enter:
            print("Two passwords do not match, try again.")
            continue
        Password = p
        break
    
    # OTP and Auto mail
    ran = random.randint(1000, 9999)
    subject = "OTP verification"
    body = f"Your parking spot sharing system login OTP: {ran}"
    send_email(Gmail, subject, body)
    print("The admin has sent an OTP to your Gmail")
    
    # check the OTP
    for i in range(2):
        try:
            otp = int(input("Enter the OTP: "))
        except ValueError:
            print("OTP is invalid. Try again.")
            continue
        
        if otp == ran:
            print("OTP is correct")
            break
        else:
            print("OTP is incorrect. Try again.")
            cur.close()
            conn.close()
            land_start()
            return
    
    # Insert into DB
    try:
        cur.execute(
            "INSERT INTO accounts (gmail, password) VALUES (%s, %s)",
            (Gmail, Password)
        )
        conn.commit()
        print("You have successfully registered.")
        cur.close()
        conn.close()
        land_login()
    except Exception as e:
        print(f"Registration failed: {e}")
        conn.rollback()
        cur.close()
        conn.close()
        land_Register()

# SIGN IN
def land_login():
    conn = get_db_connection()
    cur = conn.cursor()
    
    separator()
    print("LOGIN TO THE SYSTEM")
    
    # email checking
    while True:
        cmail=input("Enter your Email:")
        if cmail.endswith("@gmail.com") and cmail.islower():
            Gmail = cmail
            break
        else:
            print("Invalid format, Try again")
    
    # password checking
    for i in range(3):
        print("Password must be exactly 7 characters.")
        p = pwinput.pwinput(prompt='Enter password: ', mask='*')
        if len(p) != 7:
            print("Password is invalid, must be exactly 7 characters. Try again.")
        else:
            pp = p
            
            cur.execute(
                "SELECT * FROM accounts WHERE gmail = %s AND password = %s",
                (Gmail, pp)
            )
            user = cur.fetchone()
            
            if user:
                r = random.randint(1000, 9999)
                send_email(Gmail, "OTP verification", f"Your login OTP: {r}")
                print("The admin has sent an OTP to your Gmail")
                
                for i in range(2):
                    try:
                        otp_input = int(input("Enter the OTP:"))
                    except ValueError:
                        print("OTP is invalid, enter numbers only")
                        continue
                    
                    if otp_input == r:
                        print("OTP is correct\nSuccessfully Login")
                        cur.close()
                        conn.close()
                        land_menu()
                        return
                    else:
                        print("OTP is incorrect, login failed")
                        cur.close()
                        conn.close()
                        land_start()
                        return
    
    # If we reach here, password was wrong
    cur.execute("SELECT * FROM accounts WHERE gmail = %s", (Gmail,))
    user1 = cur.fetchone()
    
    if not user1:
        print("Login failed. Email is not registered.")
        cur.close()
        conn.close()
        land_start()
    else:
        while True:
            try:
                print("1: Forget password\n2: Retry login")
                choice = int(input("Please enter (1/2):"))
                if choice == 1:
                    cur.close()
                    conn.close()
                    forget_pass(None)
                elif choice == 2:
                    cur.close()
                    conn.close()
                    land_login()
                    return
                else:
                    print("invalid choice, Please enter (1/2).")
                    continue
            except ValueError:
                print("invalid choice")

# Register the parking spot
def Reg_spot():
    conn = get_db_connection()
    cur = conn.cursor()
    
    print("REGISTER YOUR PARKING SPOT")
    name = input("Enter your name: ").lower()
    place = input("Enter your place name\n example[near Hilite mall,edapally,kochi,Erankulam]: ").lower()
    
    print("Please enter the GPS coordinates from Google Maps so drivers can easily reach your location\n e.g., 74.56678,34.456789")
    while True:
        userG = input("Enter coordinates: ")
        try:
            x, y = userG.split(",")
            lat = float(x.strip())
            lon = float(y.strip())
            gps = userG
            break
        except:
            print("Invalid format.")
    
    # phone number validation
    while True:
        try:
            cnumb = int(input("Enter your Phone Number:"))
            count = len(str(cnumb))
            if count == 10:
                phone_no = cnumb
                break
            else:
                print("phone number is invalid, Try again")
        except ValueError:
            print("invalid number, Try again")
    
    # Email validation
    while True:
        cmail=input("Enter your Email:")
        b = cmail[-10:] #slicing for '@gmail.com'
        if b == "@gmail.com" and cmail.islower():
            EEmail = cmail
            break
        else:
            print("Invalid format, Try again")
    
    # Vehicle type selection
    print("which vehicles slot are you provide?")
    while True:
        try:
            print("select the vehicle\n1:bus\n2:car\n3:bike")
            a = int(input("enter Your choice(1/2/3):"))
            if a == 1:
                Vehicle = "bus"
                break
            elif a == 2:
                Vehicle = "car"
                break
            elif a == 3:
                Vehicle = "bike"
                break
            else:
                print("wrong choice, Try again, choose only (1/2/3)")
        except ValueError:
            print("choose only (1/2/3), Try again")
    
    # slot size details
    slots = input("how many slots are available: ")
    
    print("Price Details:")
    while True:
        try:
            minute = input("Enter your 10 minute parking charge: ")
            if minute.isdigit():
                minute = int(minute) // 10
                land_minute = minute
                break
            else:
                print("Invalid format, try again")
        except ValueError:
            print("Enter only a number")
    
    while True:
        try:
            hour = input("Enter your 1 hour parking charge: ")
            if hour.isdigit():
                land_hour = int(hour)
                break
            else:
                print("Invalid format, try again")
        except ValueError:
            print("Enter only a number")
    
    # Insert with PostGIS geography
    try:
        cur.execute("""
            INSERT INTO spot_data 
            (name, place, coordinates_text, location, email, vehicle, number, slots, 
             land_hour, land_minute, status)
            VALUES (%s, %s, %s, ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography,
                    %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        """, (
            name, place, gps, lon, lat,  # PostGIS: lon, lat order
            EEmail, Vehicle, int(phone_no), int(slots),
            land_hour, land_minute, 'pending'
        ))
        new_id = cur.fetchone()['id']
        conn.commit()
        
        print("Your parking spot has been registered \n admin has sent a verification email to your account\nPlease upload your ID card and land documents for verification")
        
        body = ("Dear User,\n"
                "This email is from the Parking Spot Sharing System Admin. "
                "To verify your parking spot, kindly upload:\n\n"
                "- A clear photo of your land TAX receipt document\n"
                "- A clear photo of your ID card\n\n"
                "Please ensure both images are of good quality and easy to read. "
                "You can send the documents in reply to this email\n\n"
                "Thank you for your cooperation.\n\n"
                "Warm regards,\n"
                "Parking Spot Sharing System Admin")
        
        send_email(EEmail, "upload the documents", body)
        
        # Fetch and display
        cur.execute("SELECT * FROM spot_data WHERE id = %s", (new_id,))
        spot = cur.fetchone()
        
        separator()
        print(f"""
Name : {spot.get('name', 'N/A')}
Place : {spot.get('place', 'N/A')}
Coordinates : {spot.get('coordinates_text', 'N/A')}
Email : {spot.get('email', 'N/A')}
Vehicle : {spot.get('vehicle', 'N/A')}
Number : {spot.get('number', 'N/A')}
Slots : {spot.get('slots', 'N/A')}
Status : {spot.get('status', 'N/A')}
price Details:
charge in 10 minutes : {spot.get('land_minute', 'N/A')}
charge in 1 hour : {spot.get('land_hour', 'N/A')}
if increase the parking time charge increase this Ratio
        """)
        separator()
        
    except Exception as e:
        print(f"Registration failed: {e}")
        conn.rollback()
        Reg_spot()
    finally:
        cur.close()
        conn.close()

# DELETE the details
def delete_details():
    conn = get_db_connection()
    cur = conn.cursor()
    
    print("DELETE THE SPOT IN THE SYSTEM")
    
    while True:
        cmail=input("Enter your Email:")
        if cmail.endswith("@gmail.com") and cmail.islower():
            Gmail = cmail
            break
        else:
            print("Invalid format, Try again")
    
    pl = input("Enter your place:")
    
    cur.execute("SELECT * FROM spot_data WHERE email = %s AND place = %s", (Gmail, pl))
    spot = cur.fetchone()
    
    if not spot:
        print("No spot found with this email and place")
        cur.close()
        conn.close()
        return
    
    separator()
    print(f"""
Name : {spot.get('name', 'N/A')}
Place : {spot.get('place', 'N/A')}
Coordinates : {spot.get('coordinates_text', 'N/A')}
Email : {spot.get('email', 'N/A')}
Vehicle : {spot.get('vehicle', 'N/A')}
Number : {spot.get('number', 'N/A')}
Slots : {spot.get('slots', 'N/A')}
Status : {spot.get('status', 'N/A')}
price Details:
charge in 10 min : {spot.get('land_minute', 'N/A')}
charge in 1 hour : {spot.get('land_hour', 'N/A')}
if increase the parking time charge increase this Ratio
    """)
    separator()
    
    time.sleep(2.5)
    
    cur.execute("DELETE FROM spot_data WHERE email = %s AND place = %s", (Gmail, pl))
    conn.commit()
    
    if cur.rowcount > 0:
        print("successfully deleted")
    else:
        print("deletion is failed")
    
    cur.close()
    conn.close()
    land_start()

def land_start():
    while True:
        print("1.SIGN IN\n2.SIGN UP")
        try:
            c = int(input("Enter Your choice(1/2): "))
            if c == 1:
                separator()
                land_login()
                break
            elif c == 2:
                separator()
                land_Register()
                break
            else:
                print("Please choose the correct option (1/2).")
        except ValueError:
            print("Invalid input. Please enter only numbers (1/2).")

def land_menu():
    while True:
        separator()
        print("\n MENU: \n 1:Register the Parking spot \n 2:Update the Slots size: \n 3:Delete the Parking Spot \n 4:Booking Requests \n 5:Log-out")
        
        while True:
            try:
                choice = int(input("Enter your choice:"))
                if choice == 1:
                    separator()
                    Reg_spot()
                    break
                elif choice == 2:
                    separator()
                    update_details()
                    break
                elif choice == 3:
                    separator()
                    delete_details()
                    break
                elif choice == 4:
                    separator()
                    Book_land2()
                elif choice == 5:
                    separator()
                    print("thank you for visiting our PARKING SPOT SHARING SYSTEM")
                    sys.exit()
                else:
                    print("choose only the available options, Try again")
            except ValueError:
                print("choose only the integer(1/2/3)")

# Forget password
def forget_pass(data_collection):
    conn = get_db_connection()
    cur = conn.cursor()
    
    separator()
    print("Forget password")
    
    while True:
        cmail=input("Enter your Email:")
        b = cmail[-10:] #slicing for '@gmail.com'
        if b == "@gmail.com" and cmail.islower():
            email = cmail
            break
        else:
            print("Invalid format, Try again")
    
    cur.execute("SELECT * FROM accounts WHERE gmail = %s", (email,))
    q = cur.fetchone()
    
    if q is None:
        print("This Email is not registered")
        separator()
        cur.close()
        conn.close()
        land_start()
        return
    
    for i in range(2):
        ran=random.randint(1000,9999)
        r=ran
        send_email(email, "OTP verification", f"Your parking spot sharing system OTP: {r}")
        print("The admin has sent an OTP to your Gmail")
        
        while True:
            try:
                otp=int(input("Enter the OTP:"))
                break
            except ValueError:
                print("OTP is invalid")
                continue
        
        if otp==r:
            print("OTP is correct")
            print("update your password, Login again")
            
            while True:
                print("password must be 7 character or number")
                p = pwinput.pwinput(prompt='Reset your password: ', mask='*')
                co = len(str(p))
                if co == 7:
                    re_enter = pwinput.pwinput(prompt='Re-Enter password: ', mask='*')
                    if p == re_enter:
                        new = p
                        break
                    else:
                        print("Two passwords are not match, try again")
                else:
                    print("Password is invalid, must be contain 7 number/character, Try again")
            
            # Reset Password
            cur.execute(
                "UPDATE accounts SET password = %s WHERE gmail = %s",
                (new, email)
            )
            conn.commit()
            print("password changed successfully")
            separator()
            cur.close()
            conn.close()
            return
        else:
            print("OTP is incorrect, Login failed")
    
    cur.close()
    conn.close()
    land_start()

def Book_land2():
    conn = get_db_connection()
    cur = conn.cursor()
    
    separator()
    print("Booking details")
    
    # Step 1: Landowner enters email
    while True:
        cmail = input("Enter your Email: ")
        if cmail.endswith("@gmail.com") and cmail.islower():
            email = cmail
            break
        else:
            print("Invalid format, Try again")
    
    while True:
        # Find pending requests
        cur.execute(
            "SELECT * FROM book_spot WHERE land_email = %s AND status = 'pending'",
            (email,)
        )
        pending_requests = cur.fetchall()
        
        if not pending_requests:
            print("No pending booking requests.")
            cur.close()
            conn.close()
            land_menu()
            return
        
        print(f"\nYou have {len(pending_requests)} pending booking request(s).\n")
        
        # Show all pending requests
        for req in pending_requests:
            print(
                f"Booking ID: {req.get('rid', 'N/A')} | "
                f"Driver: {req.get('driver_name', 'N/A')} | "
                f"Place: {req.get('place', 'N/A')} | "
                f"Vehicle: {req.get('vehicle', 'N/A')}"
            )
        
        # Choose booking to verify
        de = input("\nEnter the booking_id you want to verify: ")
        try:
            rid_val = int(de)
        except ValueError:
            print("Booking ID must be a number. Try again.")
            continue
        
        cur.execute(
            "SELECT * FROM book_spot WHERE rid = %s AND land_email = %s AND status = 'pending'",
            (rid_val, email)
        )
        doc = cur.fetchone()
        
        if not doc:
            print("Invalid ID or already processed. Try again.")
            continue
        
        # Show booking details
        separator()
        print(f"""
Driver Name : {doc.get('driver_name', 'N/A')}
Place : {doc.get('place', 'N/A')}
Vehicle : {doc.get('vehicle', 'N/A')}
Email : {doc.get('user_email', 'N/A')}
Contact : {doc.get('contact', 'N/A')}
park Type : {doc.get('park_type', 'N/A')}
Starting Date: {doc.get('starting_date', 'N/A')}
Ending Date: {doc.get('ending_date', 'N/A')}
Startime: {doc.get('startime', 'N/A')}
Endtime: {doc.get('endtime', 'N/A')}
        """)
        separator()
        
        print("Approve or Reject the booking request:")
        print("1. Approve\n2. Reject")
        choice = input("Enter your choice (1/2): ")
        
        # Decision
        if choice == "1":
            # Get landowner spot info
            cur.execute("SELECT * FROM spot_data WHERE email = %s", (email,))
            l = cur.fetchone()
            
            if not l:
                print("Landowner spot data not found. Cannot send location details.")
                link = "N/A"
                nu = "N/A"
            else:
                coords_text = l.get("coordinates_text", "")
                nu = l.get("number", "N/A")
                link = f"https://www.google.com/maps?q={coords_text}" if coords_text else "N/A"
            
            cur.execute(
                "UPDATE book_spot SET status = 'Approve' WHERE rid = %s AND status = 'pending' AND land_email = %s",
                (rid_val, email)
            )
            conn.commit()
            
            if cur.rowcount > 0:
                print("Booking Approved")
            else:
                print("Booking update acknowledged but no document modified (it may have been processed).")
            
            content = f"""
Dear Driver,

Your booking request has been approved.

Location: {link}
Landowner Contact: {nu}, Email: {email}

Thank you,
Parking Spot Sharing System
)
            send_email(doc.get("user_email"), "Booking Approved", content)
        
        elif choice == "2":
            cur.execute(
                "UPDATE book_spot SET status = 'Reject' WHERE rid = %s AND status = 'pending' AND land_email = %s",
                (rid_val, email)
            )
            conn.commit()
            
            if cur.rowcount > 0:
                print("Booking Rejected")
            else:
                print("Booking update acknowledged but no document modified (it may have been processed).")
            
            content = \"\"\"
Dear User,

Your booking request has been rejected. Please provide valid ID documents and try again.

Thank you,
Parking Spot Sharing System"""
            send_email(doc.get("user_email"), "Booking Rejected", content)
        
        else:
            print("Invalid choice, try again.")
            continue
        
        # Continue or Exit option
        print("\n1. Continue\n2. Exit")
        next_action = input("Enter your choice: ")
        
        if next_action == "2":
            print("Exiting...")
            cur.close()
            conn.close()
            land_menu()
            return
        elif next_action == "1":
            continue
        else:
            print("Invalid input, continuing by default.")
            continue
    
    cur.close()
    conn.close()

def log_out():
    print(" ")

if __name__ == "__main__":
    land_start()

