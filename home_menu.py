import time
from  main_land import land_start
from driver import driver_start,feed_back
from admin import admin_start

def separator():
    print("-" * 112)

def home():
    print("="*112)
    print("                PARKING SPOT SHARING SYSTEM            ")
    print("="*112)
    print("\nWelcome!..")
    separator()
    print("MENU:\n1. LANDOWNER LOGIN\n2. DRIVER LOGIN\n3. ADMIN LOGIN\n4. EXIT")
    separator()
    time.sleep(1.5)

    choice = input("Enter Your choice (1/2/3/4/5): ")
    if choice == '1':
        separator()
        print("LANDOWNER SECTION")
        separator()
        land_start()# only runs when you select 1
        separator()
        
    elif choice == '2':
        separator()
        print("DRIVER SECTION")
        separator()
        driver_start()
        separator()
        
    elif choice == '3':
        separator()
        print("ADMIN SECTION")
        separator()
        admin_start()
    
        
    elif choice == '4':
        print("Exiting... Goodbye!")
        exit()
    else:
        print("Invalid choice. Please enter a number between 1 and 5.")

if __name__ == "__main__":
    home()






    

