import psycopg2
from psycopg2.extras import RealDictCursor
from db_config import get_db_connection
from Auto_email import send_email
import pwinput
import random

def Login():
    conn = get_db_connection()
    cur = conn.cursor()
    
    print("LOGIN TO THE SYSTEM")
    
    # email checking
    while True:
        cmail = input("Enter your Email:")
        if cmail.endswith("@gmail.com") and cmail.islower():
            Gmail = cmail
            break
        else:
            print("Invalid format, Try again")
    
    # password checking
    for attempt in range(3):
        print("Password must be exactly 7 characters.")
        p = pwinput.pwinput(prompt='Enter password: ', mask='*')
        if len(p) != 7:
            print("Password is invalid, must be exactly 7 characters. Try again.")
            continue
        
        # Check credentials
        cur.execute(
            "SELECT * FROM admin_accounts WHERE gmail = %s AND password = %s",
            (Gmail, p)
        )
        user = cur.fetchone()
        
        if user:
            r = random.randint(1000, 9999)
            send_email(Gmail, "OTP verification", f"Your login OTP: {r}")
            print("The admin has sent an OTP to your Gmail")
            
            for otp_attempt in range(3):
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
                    print("OTP is incorrect")
            
            print("Login failed due to incorrect OTP")
            cur.close()
            conn.close()
            return
        else:
            # Check if email exists
            cur.execute("SELECT * FROM admin_accounts WHERE gmail = %s", (Gmail,))
            user1 = cur.fetchone()
            
            if not user1:
                print("Login failed. Email is not registered.")
                cur.close()
                conn.close()
                return
            else:
                while True:
                    try:
                        print("1: Forget password\n2: Retry login")
                        choice = int(input("Please enter (1/2):"))
                        if choice == 1:
                            cur.close()
                            conn.close()
                            forget_pass_admin()
                            return
                        elif choice == 2:
                            cur.close()
                            conn.close()
                            return Login()
                        else:
                            print("invalid choice,Please enter (1/2).")
                            continue
                    except ValueError:
                        print("invalid choice")

def forget_pass_admin():
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    separator()
    print("Forget password")
    
    while True:
        cmail = input("Enter your Email:")
        b = cmail[-10:]
        if b == "@gmail.com" and cmail.islower():
            email = cmail
            break
        else:
            print("Invalid format, Try again")
    
    cur.execute("SELECT * FROM admin_accounts WHERE gmail = %s", (email,))
    q = cur.fetchone()
    
    if q is None:
        print("This Email is not registered")
        separator()
        cur.close()
        conn.close()
        return
    
    for i in range(2):
        ran = random.randint(1000, 9999)
        r = ran
        send_email(email, "OTP verification", f"Your parking spot sharing system OTP: {r}")
        print("The admin has sent an OTP to your Gmail")
        
        while True:
            try:
                otp = int(input("Enter the OTP:"))
                break
            except ValueError:
                print("OTP is invalid")
                continue
        
        if otp == r:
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
                "UPDATE admin_accounts SET password = %s WHERE gmail = %s",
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

def separator():
    print("-" * 112)

def admin_view():
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute("SELECT * FROM spot_data WHERE status = 'Approve'")
    results = cur.fetchall()
    
    found = False
    for doc in results:
        found = True
        did = str(doc.get("id"))
        Name = doc.get("name", "N/A")
        Place_Address = doc.get("place", "N/A")
        owner_Email = doc.get("email", "N/A")
        vehicle = doc.get("vehicle", "N/A")
        phonen = doc.get("number", "N/A")
        slot = doc.get("slots", "N/A")
        
        separator()
        print(f"\n SpotId:{did} \n Name:{Name} \n Landowner mail:{owner_Email} \n Place Address:{Place_Address} \n Vehicle:{vehicle} \n Phone number:{phonen} \n Slots:{slot} \n ")
        separator()
    
    if not found:
        print("No approved parking spots found.")
    
    cur.close()
    conn.close()

def verification():
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute("SELECT * FROM spot_data WHERE status = 'pending'")
    pending_docs = cur.fetchall()
    
    if not pending_docs:
        print("No verification details")
        cur.close()
        conn.close()
        return
    
    for doc in pending_docs:
        spotid = str(doc.get("id"))
        Name = doc.get("name", "N/A")
        Place_Address = doc.get("place", "N/A")
        owner_Email = doc.get("email", "N/A")
        vehicle = doc.get("vehicle", "N/A")
        phonen = doc.get("number", "N/A")
        slot = doc.get("slots", "N/A")
        
        separator()
        print(f"\n SpotId:{spotid} \n Name:{Name} \n Landowner mail:{owner_Email} \n Place Address:{Place_Address} \n Vehicle:{vehicle} \n Phone number:{phonen} \n Slots:{slot} \n")
        separator()
        
        while True:
            print("\n 1.Approve \n 2.Reject \n 3.Skip to next \n 4.Exit verification")
            choice = input("Enter your choice:")
            
            if choice == '1':
                cur.execute(
                    "UPDATE spot_data SET status = 'Approve' WHERE id = %s",
                    (doc.get("id"),)
                )
                conn.commit()
                
                if cur.rowcount > 0:
                    print("Successfully Approved!")
                    content = """
Dear Landowner,

Admin successfully verified your documents and approved your place.
Congratulations!
"""
                    try:
                        send_email(owner_Email, "Successfully Approved", content)
                    except Exception as e:
                        print(f"Failed to send approval email: {e}")
                else:
                    print("Verification Failed")
                break
            
            elif choice == '2':
                cur.execute(
                    "UPDATE spot_data SET status = 'Reject' WHERE id = %s",
                    (doc.get("id"),)
                )
                conn.commit()
                
                if cur.rowcount > 0:
                    print("Successfully Rejected!")
                    content1 = """
Dear Landowner,

Admin reviewed your documents and has rejected your place.
Please ensure you upload only relevant documents and correct details.

Regards,
Admin - Parking spot sharing System"""

                    try:
                        send_email(owner_Email, "Rejected Your place", content1)
                    except Exception as e:
                        print(f"Failed to send rejection email: {e}")
                else:
                    print("Verification Failed")
                break
            
            elif choice == '3':
                print("Skipping to next pending record...")
                break
            
            elif choice == '4':
                print("Exiting verification.")
                cur.close()
                conn.close()
                return
            
            else:
                print("Enter only the (1/2/3/4), Try again")
    
    print("Verification run complete.")
    cur.close()
    conn.close()

def driver_details():
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute("SELECT * FROM driver_details")
    spots = cur.fetchall()
    
    found = False
    for spot in spots:
        found = True
        separator()
        print(f"""
        Owner Mail : {spot.get('gmail', 'N/A')}
        Place : {spot.get('place', 'N/A')}
        Vehicle : {spot.get('vehicle', 'N/A')}
        GPS : [{spot.get('gps_lat', 'N/A')}, {spot.get('gps_lon', 'N/A')}]
        Max Dist : {spot.get('max_d', 'N/A')} 
        """)
        separator()
    
    if not found:
        print("No driver details found.")
    
    cur.close()
    conn.close()

def view_booking():
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute("SELECT * FROM book_spot")
    spots = cur.fetchall()
    
    found = False
    for spot in spots:
        found = True
        separator()
        print(f"""
land_owner : {spot['land_email']}
Driver Name : {spot['driver_name']}
Place : {spot['place']}
Vehicle : {spot['vehicle']}
Email : {spot['user_email']}
Contact : {spot['contact']}
Starting_Date: {spot['starting_date']}
Ending_Date: {spot['ending_date']}
Startime: {spot['startime']}
Endtime: {spot['endtime']}
        """)
    
    if not found:
        print("No bookings found.")
    
    cur.close()
    conn.close()

def feedback():
    conn = get_db_connection()
    cur = conn.cursor()
    
    while True:
        cmail = input("Enter your Email:")
        b = cmail[-10:]
        if b == "@gmail.com" and cmail.islower():
            Gmail = cmail
            break
        else:
            print("Invalid format, Try again")
    
    feed = input("Enter Your Feedback:")
    
    cur.execute(
        "INSERT INTO feed_back (email, user_type, feedback) VALUES (%s, %s, %s)",
        (Gmail, "admin", feed)
    )
    conn.commit()
    
    if cur.rowcount > 0:
        print("Thank you for your Feedback")
    else:
        print("Failed")
    
    cur.close()
    conn.close()

def admin_start():
    print("---------------ADMIN SECTION-------------------")
    
    while True:
        print("1.LOG-IN \n2.QUIT")
        try:
            c = int(input("Enter Your choice(1/2): "))
            if c == 1:
                separator()
                Login()
            elif c == 2:
                separator()
                print("Exiting admin section.")
                break
            else:
                print("Please choose the correct option (1/2).")
        except ValueError:
            print("Invalid input. Please enter only numbers (1/2).")

def land_menu():
    print("ADMIN MENU:")
    
    while True:
        separator()
        print("1:View the parking spot details\n2:Verify the Land_details\n3:View Driver Details\n4:View the Booking Details\n5:Logout")
        try:
            choice = int(input("Enter your choice:"))
            if choice == 1:
                separator()
                admin_view()
            elif choice == 2:
                separator()
                verification()
            elif choice == 3:
                separator()
                driver_details()
            elif choice == 4:
                separator()
                view_booking()
            elif choice == 5:
                separator()
                print("thank you for visiting our PARKING SPOT SHARING SYSTEM")
                import sys
                sys.exit()
                return
            else:
                print("choose only the available options, Try again")
        except ValueError:
            print("choose only the integer(1/2/3/4/5)")

if __name__ == "__main__":
    admin_start()