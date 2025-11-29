import json
import pandas as pd  # Standard alias for pandas

def load_student_data():
    """
    This function opens and loads the student data from the JSON file.
    """
    try:
        with open('students.json', 'r') as file:
            data = json.load(file)
            return data
    except FileNotFoundError:
        print("ERROR: students.json file not found. Returning empty list.")
        return []
    
def find_student_by_room(room_to_find, student_list):
    """
    This function searches the list of students for a matching room number.
    """
    for student in student_list:
        if student["room_number"] == room_to_find:
            return student  # We found the student! Return their details.
    
    return None # We looped through everyone and found no match.

def save_student_data(student_list):
    """
    Saves data to JSON AND updates the Excel backup in Real-Time.
    """
    # 1. Save to JSON (Fast & Essential)
    try:
        with open('students.json', 'w') as file:
            json.dump(student_list, file, indent=4)
    except Exception as e:
        print(f"CRITICAL ERROR: Could not save JSON: {e}")

    # 2. Save to Excel (The Real-Time Backup)
    # We re-use the export function we already wrote!
    try:
        export_to_excel(student_list)
        # We print to the terminal just so you know it happened in the background
        print(">> Real-time Excel backup updated successfully.")
    except PermissionError:
        # This happens if you have the Excel file OPEN in the background
        print(">> WARNING: Could not update Excel because the file is open.")
    except Exception as e:
        print(f">> WARNING: Could not update Excel backup: {e}")

def add_new_student(new_student, student_list):
    """
    This function adds a new student dictionary to the list and saves the file.
    """
    # Step 1: Add this new student to our list
    student_list.append(new_student)

    # Step 2: Save the *entire* updated list back to the file
    save_student_data(student_list)

    print(f"\n--- Student {new_student['name']} added to room {new_student['room_number']}! ---")
    return student_list # Return the new, updated list

def load_room_config():
    """
    Loads the room configuration (capacity, AC, etc.) from the JSON file.
    """
    try:
        with open('rooms_config.json', 'r') as file:
            return json.load(file)
    except FileNotFoundError:
        return []

def get_room_occupancy(room_number, student_list):
    """
    Counts how many students are currently living in a specific room.
    Returns the count (integer).
    """
    count = 0
    for student in student_list:
        if student['room_number'] == room_number:
            count += 1
    return count   

def export_to_excel(student_list):
    """
    Converts the FULL student profile to an Excel file.
    """
    if not student_list:
        return False, "No students to export."
        
    try:
        # 1. Convert list of dictionaries to a DataFrame
        df = pd.DataFrame(student_list)
        
        # 2. Define the Perfect Column Order
        # We list EVERY field we want in the Excel sheet
        desired_columns = [
            "room_number", 
            "name", 
            "contact", 
            "rent_status",      # Money stuff together
            "payment_mode",
            "advance_amount",
            "dob",              # Personal stuff
            "college",
            "work_place",
            "father_name",      # Family stuff
            "father_number",
            "mother_name",
            "mother_number",
            "hometown",         # Address stuff
            "address",
            "id_proof",
            "agreement_submitted"
        ]
        
        # 3. Filter and Reorder
        # Only keep columns that actually exist in our data (to prevent errors if fields are missing)
        final_cols = [c for c in desired_columns if c in df.columns]
        df = df[final_cols]
        
        # 4. Rename Columns for a "Pro" look (Optional but nice)
        df.rename(columns={
            "room_number": "Room No",
            "name": "Student Name",
            "rent_status": "Status",
            "dob": "Date of Birth",
            "father_name": "Father Name",
            "mother_name": "Mother Name"
        }, inplace=True)
        
        # 5. Save to Excel
        filename = "pg_student_records_full.xlsx"
        df.to_excel(filename, index=False)
        
        return True, f"Full Database exported to {filename}!"
        
    except Exception as e:
        return False, f"Error exporting data: {e}"

def delete_student(room_number, student_name, student_list):
    """
    Removes a specific student (matching Room AND Name) from the list.
    """
    # Create a new list, keeping everyone who DOES NOT match both room & name
    new_list = []
    for s in student_list:
        if s['room_number'] == room_number and s['name'] == student_name:
            continue # Skip this student (effectively deleting them)
        new_list.append(s)
    
    # Save the changes
    save_student_data(new_list)
    
    return new_list

def calculate_financials(student_list, room_config):
    """
    Calculates:
    1. Total Potential Revenue (Sum of all beds * their prices)
    2. Total Collected Revenue (Sum of prices for students marked 'Paid')
    """
    total_potential = 0
    total_collected = 0
    
    # 1. Calculate Potential (Based on Rooms)
    # Even if a bed is empty, it represents potential money
    for room in room_config:
        capacity = room['capacity']
        price = room.get('price', 0) # Use 0 if price is missing
        total_potential += (capacity * price)
        
    # 2. Calculate Collected (Based on Students who have PAID)
    # We need to find the price of the room the student is in
    for student in student_list:
        if student.get('rent_status') == "Paid":
            # Find the price of their room
            room_num = student['room_number']
            # Find matching room config
            # (In a real app, we might optimize this search, but this is fine for 85 students)
            for r in room_config:
                if r['room_number'] == room_num:
                    price = r.get('price', 0)
                    total_collected += price
                    break
                    
    return total_potential, total_collected

def save_room_config(room_data_list):
    """
    Saves the updated room configuration (prices) to JSON.
    """
    try:
        with open('rooms_config.json', 'w') as file:
            json.dump(room_data_list, file, indent=4)
        return True
    except Exception as e:
        print(f"Error saving room config: {e}")
        return False


# --- This is the main part of our program ---
if __name__ == "__main__":

    # We only need to load the data ONCE, when the program starts.
    student_list = load_student_data()
    print(f"Welcome to the PG Student Manager! Loaded {len(student_list)} students.")

    # This loop will run forever, showing the menu again and again
    while True:
        print("\n--- Main Menu ---")
        print("1. View Student Details")
        print("2. Add New Student")
        print("3. View All Students")
        print("Type 'quit' to exit.")

        # --- Get the user's choice ---
        choice = input("Enter your choice (1, 2, 3, or 'quit'): ")

        if choice == '1':
            print("--- View Student Details ---")
            try:
                # 1. Get the room number from the user
                room_to_find = input("Enter the room number to view: ")

                # 2. Convert the user's input (a string) into a number (integer)
                room_to_find = int(room_to_find)

                # 3. Call our existing search function
                found_student = find_student_by_room(room_to_find, student_list)

                # 4. Print the result
                if found_student:
                    print("\n--- Student Found! ---")
                    print(f"Name: {found_student['name']}")
                    print(f"Room: {found_student['room_number']}")
                    print(f"Contact: {found_student['contact']}")
                else:
                    print(f"--- No student found in room {room_to_find} ---")

            except ValueError:
                # This block runs if the int() conversion in step 2 fails
                print("Invalid input. Room number must be a number (e.g., 101).")


        elif choice == '2':
            print("--- Add New Student ---")
            try:
                # 1. Get details and validate numbers
                room = input("Enter new student's room number: ")
                room = int(room) # This line can cause a ValueError

                name = input("Enter new student's full name: ")
                contact = input("Enter new student's contact number: ")

                # 2. Check if room is already taken
                if find_student_by_room(room, student_list):
                    print(f"ERROR: Room {room} is already occupied. Aborting.")
                else:
                    # 3. Create the new student dictionary
                    new_student_data = {
                    "room_number": room,
                    "name": name,
                    "contact": contact,
                    "rent_status": "Pending",  # <--- New Field
                    "payment_mode": "-"        # <--- New Field
                    }

                    # 4. Call our new add function
                    student_list = add_new_student(new_student_data, student_list)
                    # We MUST update our local student_list variable!

            except ValueError:
                # This block runs if int() conversion fails
                print("Invalid input. Room number and rent day must be numbers.")




        elif choice == '3':
            print("--- All Students ---")
            # print(student_list) # This is a bit messy, let's format it
            for student in student_list:
                print(f"- Room {student['room_number']}: {student['name']}")

        elif choice == 'quit':
            print("Exiting program. Goodbye!")
            break  # This is the command to EXIT the 'while True' loop

        else:
            print("Invalid choice. Please enter 1, 2, 3, or 'quit'.")