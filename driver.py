import psycopg2
from psycopg2.extras import RealDictCursor
from db_config import get_db_connection

import pwinput
from Auto_email import send_email
import random
from Gpsconverter import geo_converter

def separator():
    print("-" * 112)

def driver_Reg():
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
            driver_start()
            return
    
    # Insert into DB
    try:
        cur.execute(
            "INSERT INTO driver_account (gmail, password) VALUES (%s, %s)",
            (Gmail, Password)
        )
        conn.commit()
        print("You have successfully registered.")
        cur.close()
        conn.close()
        driver_login()
    except Exception as e:
        print(f"Registration failed: {e}")
        conn.rollback()
        cur.close()
        conn.close()
        driver_start()

def driver_login():
    conn = get_db_connection()
    cur = conn.cursor()
    
    print("LOGIN TO THE SYSTEM")
    
    while True:
        cmail=input("Enter your Email:")
        if cmail.endswith("@gmail.com") and cmail.islower():
            Gmail = cmail
            break
        else:
            print("Invalid format, Try again")
    
    # password checking
    while True:
        print("Password must be exactly 7 characters.")
        p = pwinput.pwinput(prompt='Enter password: ', mask='*')
        if len(p) != 7:
            print("Password is invalid, must be exactly 7 characters. Try again.")
            continue
        else:
            pp = p
            
            # Check credentials
            cur.execute(
                "SELECT * FROM driver_account WHERE gmail = %s AND password = %s",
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
                        driver_menu()
                        return
                    else:
                        print("OTP is incorrect, login failed")
                        cur.close()
                        conn.close()
                        driver_start()
                        return
            else:
                # Check if email exists
                cur.execute("SELECT * FROM driver_account WHERE gmail = %s", (Gmail,))
                user1 = cur.fetchone()
                
                if not user1:
                    print("Login failed. Email is not registered.")
                    cur.close()
                    conn.close()
                    driver_start()
                    return
                else:
                    while True:
                        try:
                            print("1: Forget password\n2: Retry login")
                            choice = int(input("Please enter (1/2):"))
                            if choice == 1:
                                cur.close()
                                conn.close()
                                forget_pass_driver()
                                driver_login()
                                return
                            elif choice == 2:
                                cur.close()
                                conn.close()
                                driver_login()
                                return
                            else:
                                print("invalid choice, Please enter (1/2).")
                                continue
                        except ValueError:
                            print("invalid choice")

def forget_pass_driver():
    """Forget password for driver"""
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
    
    cur.execute("SELECT * FROM driver_account WHERE gmail = %s", (email,))
    q = cur.fetchone()
    
    if q is None:
        print("This Email is not registered")
        separator()
        cur.close()
        conn.close()
        driver_start()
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
            
            # Update password
            cur.execute(
                "UPDATE driver_account SET password = %s WHERE gmail = %s",
                (new, email)
            )
            conn.commit()
            print("password changed successfully")
            separator()
            cur.close()
            conn.close()
            return
        else:
            print("OTP is incorrect, Try again")
    
    cur.close()
    conn.close()
    driver_start()

def driver_view():
    conn = get_db_connection()
    cur = conn.cursor()
    
    while True:
        try:
            pl = input("Enter your place: ")
            gps = geo_converter(pl)
            if gps:
                print(f"Coordinates: {gps}")
                break
            else:
                print("Place not found — try again.")
        except Exception as e:
            print("Failed — type only relevant place names available in Google Maps.")
    
    x, y = gps  # x=lat, y=lon from geo_converter
    
    while True:
        try:
            print("\nselect the vehicle\n1:bus\n2:car\n3:bike")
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
    
    while True:
        try:
            mad = int(input("Enter the search Radius (km):"))
            max_d = mad * 1000  # convert to meters
            break
        except ValueError:
            print("invalid, Try again")
    
    # PostGIS query - ST_DWithin for geography (meters)
    # geo_converter returns [lat, lon], PostGIS needs (lon, lat)
    sql = """
        SELECT id, name, place, email, vehicle, number, slots, 
               land_hour, land_minute, coordinates_text,
               ST_Distance(
                   location::geography,
                   ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography
               ) AS distance_meters
        FROM spot_data
        WHERE vehicle = %s
          AND status = 'Approve'
          AND ST_DWithin(
                  location::geography,
                  ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography,
                  %s
              )
        ORDER BY distance_meters ASC
    """
    
    cur.execute(sql, (y, x, Vehicle, y, x, max_d))
    results = cur.fetchall()
    
    if not results:
        print(f"No parking spots available within {mad} km for vehicle '{Vehicle}'.")
        cur.close()
        conn.close()
        driver_menu()
        return
    
    for d6 in results:
        distance_km = round(d6['distance_meters'] / 1000, 2)
        print(f"""
spot id : {d6.get('id', 'N/A')}
Name : {d6.get('name', 'N/A')}
Place : {d6.get('place', 'N/A')}
Email : {d6.get('email', 'N/A')}
Vehicle : {d6.get('vehicle', 'N/A')}
Number : {d6.get('number', 'N/A')}
Slots : {d6.get('slots', 'N/A')}
distance to parking spot: {distance_km} km
price Details:
charge in 10 minutes : {d6.get('land_minute', 'N/A')}
charge in 1 hour : {d6.get('land_hour', 'N/A')}
if increase the parking time charge increase this Ratio
        """)
        separator()
    
    while True:
        print("You want to book the spot")
        print("1.yes\n2.No")
        c1 = input("Enter your choice(1/2)")
        
        if c1 == '2':
            cur.close()
            conn.close()
            driver_menu()
            return
        elif c1 == '1':
            # book the place
            separator()
            print("Book the spot")
            
            while True:
                try:
                    cid = int(input("which spot you want book\nenter the spot Id:"))
                    break
                except ValueError:
                    print("Enter only the id, Try again")
            
            while True:
                cmail=input("Enter your Email:")
                b = cmail[-10:] #slicing for '@gmail.com'
                if b == "@gmail.com" and cmail.islower():
                    Gmail = cmail
                    break
                else:
                    print("Invalid format, Try again")
            
            driver_name = input("Enter your Name:")
            place = input("Enter your place:")
            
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
            
            print("Parking Types: \n 1.Short Time(1-59 minutes) \n 2:Hour wise ")
            typex = input("Enter Your choice(1/2):")
            if typex == '1':
                park_type = "Short Time"
            elif typex == '2':
                park_type = "Hour Wise"
            else:
                park_type = "Unknown"
            
            # Date input
            while True:
                print("Enter parking starting Date:")
                date_input = input("(DD/MM/YYYY): ").strip()
                if len(date_input) == 10 and date_input[2] == "/" and date_input[5] == "/":
                    dd, mm, yyyy = date_input[:2], date_input[3:5], date_input[6:]
                    if dd.isdigit() and mm.isdigit() and yyyy.isdigit():
                        da = date_input
                        break
                    else:
                        print("Day, month, and year must be numbers. Try again.")
                else:
                    print("Invalid format. Please enter date as DD/MM/YYYY.")
            
            while True:
                print("Enter parking Ending Date:")
                date_input1 = input("eg: (DD/MM/YYYY): ").strip()
                if len(date_input1) == 10 and date_input1[2] == "/" and date_input1[5] == "/":
                    dd, mm, yyyy = date_input1[:2], date_input1[3:5], date_input1[6:]
                    if dd.isdigit() and mm.isdigit() and yyyy.isdigit():
                        da1 = date_input1
                        break
                    else:
                        print("Day, month, and year must be numbers. Try again.")
                else:
                    print("Invalid format. Please enter date as DD/MM/YYYY.")
            
            # Time input
            while True:
                date_input = input("Enter Starting time (eg:10:20pm) ").strip()
                if (
                    len(date_input) == 7
                    and date_input[2] == ":"
                    and date_input[5:].lower() in ("am", "pm")
                    and date_input[:2].isdigit()
                    and date_input[3:5].isdigit()
                ):
                    startime = date_input
                    break
                else:
                    print("Invalid format. Please use hh:mmam or hh:mmpm (e.g., 09:30am).")
            
            while True:
                time_input1 = input("Enter Ending time (eg:10:20pm) ").strip()
                if (
                    len(time_input1) == 7
                    and time_input1[2] == ":"
                    and time_input1[5:].lower() in ("am", "pm")
                    and time_input1[:2].isdigit()
                    and time_input1[3:5].isdigit()
                ):
                    endtime = time_input1
                    break
                else:
                    print("Invalid format. Please use hh:mmam or hh:mmpm (e.g., 09:30am).")
            
            # Phone number
            while True:
                try:
                    cnumb = int(input("Enter your Phone Number:"))
                    count = len(str(cnumb))
                    if count == 10:
                        driver_contact = cnumb
                        break
                    else:
                        print("phone number is invalid, Try again")
                except ValueError:
                    print("phone number is invalid, Try again")
            
            # Billing
            print("Billing:")
            cur.execute("SELECT * FROM spot_data WHERE id = %s", (cid,))
            ww = cur.fetchone()
            
            if not ww:
                print(f"No spot found for id={cid}")
                cur.close()
                conn.close()
                driver_menu()
                return
            
            try:
                land_minute = int(ww.get("land_minute", 0))
            except (TypeError, ValueError):
                raise ValueError("land_minute is missing or not an integer")
            
            try:
                land_hour = int(ww.get("land_hour", 0))
            except (TypeError, ValueError):
                raise ValueError("land_hour is missing or not an integer")
            
            if park_type == "Short Time":
                while True:
                    try:
                        minute = input("how many minute: ")
                        if minute.strip().isdigit():
                            minute = int(minute)
                            if minute < 0:
                                print("Enter a non-negative number")
                                continue
                            user_minute = minute
                            estimate_min = (minute // 10) * land_minute
                            print(f"parking charge for {minute} minutes : {estimate_min}₹")
                            break
                        else:
                            print("Invalid format, try again")
                    except ValueError:
                        print("Enter only a number")
            else:
                while True:
                    try:
                        hour = input("How many hours: ")
                        if hour.replace('.', '', 1).strip().isdigit():
                            hour = float(hour)
                            if hour < 0:
                                print("Enter a non-negative number")
                                continue
                            user_hour = hour
                            estimate_hour = hour * land_hour
                            print(f"Parking charge for {hour} hours: {estimate_hour}₹")
                            break
                        else:
                            print("Invalid format, try again")
                    except ValueError:
                        print("Enter only a number")
            
            from datetime import datetime
            booking_time = datetime.now()
            
            # Insert driver details
            cur.execute ("""
                INSERT INTO driver_details (gmail, place, gps_lat, gps_lon, vehicle, max_d, park_type)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (Gmail, pl, x, y, Vehicle, max_d, park_type))
            conn.commit()
            
            # Get landowner email from spot_data
            cur.execute("SELECT email, coordinates_text FROM spot_data WHERE id = %s", (cid,))
            spot_row = cur.fetchone()
            if not spot_row:
                print("Spot not found")
                cur.close()
                conn.close()
                driver_menu()
                return
            
            GGmail = spot_row['email']
            
            # Send email to landowner
            content = f"""Dear landowner,

Good news — a driver has booked your parking spot.

admin requested to the Driving Licence photo and car RC book photo for confirmation.
you check your email and verify the document. and give approve or reject the booking.

log in landowner section. give approve or rejection.

Driver name : {driver_name}
Place : {place}
Vehicle : {Vehicle}
Contact : {driver_contact}
Time : {booking_time}

Please be ready to grant access to the driver at the scheduled time.

if your approve the booking update the slot number

Thank you,
Local parking spot sharing Team
"""
            send_email(GGmail, "booking Email for parkshare", content)
            
            # Get next rid
            cur.execute("SELECT COALESCE(MAX(rid), 0) + 1 AS next_rid FROM book_spot")
            next_id = cur.fetchone()['next_rid']
            
            # Insert booking
            cur.execute("""
                INSERT INTO book_spot 
                (rid, land_email, user_email, driver_name, place, gps_lat, gps_lon, 
                 vehicle, contact, time, max_distance, park_type, starting_date, 
                 ending_date, startime, endtime, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                next_id, GGmail, Gmail, driver_name, pl, x, y, Vehicle, driver_contact,
                booking_time, max_d, park_type, da, da1, startime, endtime, 'pending'
            ))
            conn.commit()
            
            # Send confirmation to driver
            al = spot_row.get('coordinates_text', f'{x},{y}')
            link = f"https://www.google.com/maps?q={al}"
            content1 = f"""
Dear Driver,

Your booking request has been submitted and is pending landowner approval.

Location: {link}
Landowner Contact: Email: {GGmail}

Thank you,
Parking Spot Sharing System
"""
            send_email(Gmail, "Booking Submitted", content1)
            
            print("Booking submitted successfully!")
            cur.close()
            conn.close()
            driver_menu()
            return

def feed_back():
    conn = get_db_connection()
    cur = conn.cursor()
    
    separator()
    print("FEEDBACK:")
    
    while True:
        cmail=input("Enter your Email:")
        if cmail.endswith("@gmail.com") and cmail.islower():
            Gmail = cmail
            break
        else:
            print("Invalid format, Try again")
    
    opinion = input("Enter Your feedback:")
    
    cur.execute(
        "INSERT INTO feed_back (email, feedback) VALUES (%s, %s)",
        (Gmail, opinion)
    )
    conn.commit()
    print("Thank you for your feedback!")
    
    cur.close()
    conn.close()

def booking_status():
    conn = get_db_connection()
    cur = conn.cursor()
    
    separator()
    print("BOOKING STATUS")
    
    while True:
        cmail=input("Enter your Email:")
        if cmail.endswith("@gmail.com") and cmail.islower():
            Gmail = cmail
            break
        else:
            print("Invalid format, Try again")
    
    cur.execute("SELECT * FROM book_spot WHERE user_email = %s", (Gmail,))
    doc = cur.fetchone()
    
    if not doc:
        print("No booking found for this email.")
        cur.close()
        conn.close()
        return
    
    separator()
    print(f"""
Driver Name : {doc.get('driver_name', 'N/A')}
Place : {doc.get('place', 'N/A')}
Vehicle : {doc.get('vehicle', 'N/A')}
Email : {doc.get('user_email', 'N/A')}
Contact : {doc.get('contact', 'N/A')}
Starting_Date : {doc.get('starting_date', 'N/A')}
Ending_Date : {doc.get('ending_date', 'N/A')}
Startime : {doc.get('startime', 'N/A')}
Endtime : {doc.get('endtime', 'N/A')}
Status : {doc.get('status', 'N/A')}
    """)
    separator()
    
    cur.close()
    conn.close()

def user_delete():
    conn = get_db_connection()
    cur = conn.cursor()
    
    separator()
    print("Delete The Booking")
    
    while True:
        cmail=input("Enter your Email:")
        if cmail.endswith("@gmail.com") and cmail.islower():
            Gmail = cmail
            break
        else:
            print("Invalid format, Try again")
    
    cur.execute("DELETE FROM book_spot WHERE user_email = %s", (Gmail,))
    conn.commit()
    
    if cur.rowcount > 0:
        print("Successfully Deleted booking")
    else:
        print("No booking found to delete")
    
    cur.close()
    conn.close()

def driver_start():
    separator()
    print("Welcome to the DRIVER SECTION")
    
    while True:
        separator()
        print("1.SIGN IN\n2.SIGN UP")
        try:
            c = int(input("Enter Your choice(1/2): "))
            if c == 1:
                print("----------------------------------------------------------------------------------------------------------------")
                driver_login()
                break
            elif c == 2:
                separator()
                driver_Reg()
                break
            else:
                print("Please choose the correct option (1/2).")
        except ValueError:
            print("Invalid input. Please enter only numbers (1/2).")

def driver_menu():
    separator()
    print("MENU:")
    
    while True:
        print("\n 1:View and book the parking spots\n 2:booking status\n 3:Delete The booking\n 4:Log-out ")
        
        while True:
            try:
                choice = int(input("Enter your choice:"))
                if choice == 1:
                    driver_view()
                    break
                elif choice == 2:
                    booking_status()
                    break
                elif choice == 3:
                    user_delete()
                    break
                elif choice == 4:
                    print("thank you for visiting our PARKING SPOT SHARING SYSTEM")
                    separator()
                    import sys
                    sys.exit()
                else:
                    print("choose only the available options, Try again")
            except ValueError:
                print("choose only the integer(1/2/3/4)")

if __name__ == "__main__":
    driver_start()