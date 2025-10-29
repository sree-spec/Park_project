
#PostgreSQL connect
import psycopg2
from psycopg2.extras import RealDictCursor
from db_config import get_db_connection

def separator():
    print("-" * 112)

#update the spot details
def update_details():
    conn = get_db_connection()
    cur = conn.cursor()

    #check the email validation
    while True:
        cmail=input("Enter your Email:")
        b = cmail[-10:] #slicing for '@gmail.com'
        if b == "@gmail.com" and cmail.islower():
            email = cmail
            break
        else:
            print("Invalid format, Try again")

    pl=input("Enter your place:")

    print("which field is want to change:")

    cur.execute("SELECT * FROM spot_data WHERE email = %s AND place = %s", (email, pl))
    fil = cur.fetchone()

    if not fil:
        print("No spot found with this email and place")
        cur.close()
        conn.close()
        return

    separator()
    print(f"""
Name : {fil.get('name', 'N/A')}
Place : {fil.get('place', 'N/A')}
Coordinates : {fil.get('coordinates_text', 'N/A')}
Email : {fil.get('email', 'N/A')}
Vehicle : {fil.get('vehicle', 'N/A')}
Number : {fil.get('number', 'N/A')}
Slots : {fil.get('slots', 'N/A')}
Status : {fil.get('status', 'N/A')}
price Details:
charge in 10 min : {fil.get('land_minute', 'N/A')}
charge in 1 hour : {fil.get('land_hour', 'N/A')}
    """)
    separator()

    while True:
        print(" 1:vehicle\n2:slots\n3:phone number\n4:Update the charge\n5:Exit")

        while True:
            try:
                choice = int(input("Enter your choice (1/2/3/4/5):"))
                break
            except ValueError:
                print("choose only the numbers(1/2/3/4/5)")

        # update the vehicle
        if choice == 1:
            print("update the Vehicle")
            while True:
                try:
                    print("select the vehicle \n 1:bus \n 2:car \n 3:bike")
                    a = int(input("enter Your choice:"))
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

            cur.execute(
                "UPDATE spot_data SET vehicle = %s WHERE email = %s AND place = %s",
                (Vehicle, email, pl)
            )
            conn.commit()

            if cur.rowcount > 0:
                print("successfully updated")

                cur.execute("SELECT * FROM spot_data WHERE email = %s AND place = %s", (email, pl))
                ve = cur.fetchone()

                separator()
                print(f"""
Name : {ve.get('name', 'N/A')}
Place : {ve.get('place', 'N/A')}
Coordinates : {ve.get('coordinates_text', 'N/A')}
Email : {ve.get('email', 'N/A')}
Vehicle : {ve.get('vehicle', 'N/A')}
Number : {ve.get('number', 'N/A')}
Slots : {ve.get('slots', 'N/A')}
Status : {ve.get('status', 'N/A')}
price Details:
charge in 10 min : {ve.get('land_minute', 'N/A')}
charge in 1 hour : {ve.get('land_hour', 'N/A')}
                """)
                separator()
            else:
                print("updation failed")

        # update the slot details
        elif choice == 2:
            print("update your slot details")
            while True:
                try:
                    s = int(input("Enter available slots:"))
                    cur.execute(
                        "UPDATE spot_data SET slots = %s WHERE email = %s AND place = %s",
                        (s, email, pl)
                    )
                    conn.commit()
                    break
                except ValueError:
                    print("invalid, Try again")

            if cur.rowcount > 0:
                print("successfully updated the slot")

                cur.execute("SELECT * FROM spot_data WHERE email = %s AND place = %s", (email, pl))
                st = cur.fetchone()

                separator()
                print(f"""
Name : {st.get('name', 'N/A')}
Place : {st.get('place', 'N/A')}
Coordinates : {st.get('coordinates_text', 'N/A')}
Email : {st.get('email', 'N/A')}
Vehicle : {st.get('vehicle', 'N/A')}
Number : {st.get('number', 'N/A')}
Slots : {st.get('slots', 'N/A')}
Status : {st.get('status', 'N/A')}
price Details:
charge in 10 min : {st.get('land_minute', 'N/A')}
charge in 1 hour : {st.get('land_hour', 'N/A')}
                """)
                separator()
            else:
                print("Updation is failed")

        # update the phone number
        elif choice == 3:
            print("update your Phone number")

            # check phone number
            while True:
                try:
                    cnumb = int(input("Enter new phone Number:"))
                    count = len(str(cnumb))
                    if count == 10:
                        phone_no = cnumb
                        break
                    else:
                        print("phone number is invalid, Try again")
                except ValueError:
                    print("invalid number, Try again")

            cur.execute(
                "UPDATE spot_data SET number = %s WHERE email = %s AND place = %s",
                (phone_no, email, pl)
            )
            conn.commit()

            if cur.rowcount > 0:
                print("successfully update the phone number")

                cur.execute("SELECT * FROM spot_data WHERE email = %s", (email,))
                nu = cur.fetchone()

                separator()
                print(f"""
Name : {nu.get('name', 'N/A')}
Place : {nu.get('place', 'N/A')}
Coordinates : {nu.get('coordinates_text', 'N/A')}
Email : {nu.get('email', 'N/A')}
Vehicle : {nu.get('vehicle', 'N/A')}
Number : {nu.get('number', 'N/A')}
Slots : {nu.get('slots', 'N/A')}
Status : {nu.get('status', 'N/A')}
price Details:
charge in 10 min : {nu.get('land_minute', 'N/A')}
charge in 1 hour : {nu.get('land_hour', 'N/A')}
                """)
                separator()
            else:
                print("Updation is failed, Try again")

        elif choice == 5:
            break

        elif choice == 4:
            separator()
            print("Update the Price details:")
            pricem = input("Enter 10 minute rate:")
            priceh = input("Enter 1 hour rate:")

            cur.execute(
                "UPDATE spot_data SET land_minute = %s, land_hour = %s WHERE email = %s AND place = %s",
                (pricem, priceh, email, pl)
            )
            conn.commit()

            cur.execute("SELECT * FROM spot_data WHERE email = %s AND place = %s", (email, pl))
            we = cur.fetchone()

            print(f"""
Name : {we.get('name', 'N/A')}
Place : {we.get('place', 'N/A')}
Coordinates : {we.get('coordinates_text', 'N/A')}
Email : {we.get('email', 'N/A')}
Vehicle : {we.get('vehicle', 'N/A')}
Number : {we.get('number', 'N/A')}
Slots : {we.get('slots', 'N/A')}
Status : {we.get('status', 'N/A')}
price Details:
charge in 10 min : {we.get('land_minute', 'N/A')}
charge in 1 hour : {we.get('land_hour', 'N/A')}
            """)

        else:
            print("choose the correct option")

    cur.close()
    conn.close()