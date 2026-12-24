import webbrowser
from urllib.parse import quote
import tkinter as tk
from tkinter import ttk, messagebox # <--- Added messagebox
from main import load_student_data, find_student_by_room, add_new_student, save_student_data, load_room_config, get_room_occupancy, export_to_excel, delete_student, calculate_financials,save_room_config

# --- Pure Black Theme Palette ---
BG_BLACK = "#000000"
BG_SURFACE = "#111111"
BG_CONTROL = "#1a1a1a"
BG_BORDER = "#2a2a2a"
FG_TEXT = "#ffffff"
SEL_BG = "#2f60d8"

app_window = tk.Tk()
app_window.configure(bg=BG_BLACK)

# Defaults for classic tk.* widgets (and combobox dropdown listboxes)
app_window.option_add("*Toplevel.background", BG_BLACK)
app_window.option_add("*Frame.background", BG_BLACK)
app_window.option_add("*Label.background", BG_BLACK)
app_window.option_add("*Label.foreground", FG_TEXT)
app_window.option_add("*Entry.background", BG_SURFACE)
app_window.option_add("*Entry.foreground", FG_TEXT)
app_window.option_add("*Entry.insertBackground", FG_TEXT)
app_window.option_add("*Entry.highlightBackground", BG_BORDER)
app_window.option_add("*Entry.highlightColor", SEL_BG)
app_window.option_add("*Button.background", BG_CONTROL)
app_window.option_add("*Button.foreground", FG_TEXT)
app_window.option_add("*Button.activeBackground", BG_BORDER)
app_window.option_add("*Button.activeForeground", FG_TEXT)
app_window.option_add("*TCombobox*Listbox.background", BG_SURFACE)
app_window.option_add("*TCombobox*Listbox.foreground", FG_TEXT)
app_window.option_add("*TCombobox*Listbox.selectBackground", SEL_BG)
app_window.option_add("*TCombobox*Listbox.selectForeground", FG_TEXT)

# Configure ttk widgets with 'clam' so pure black colors apply cleanly
style = ttk.Style()
style.theme_use("clam")
style.configure(
    ".",
    background=BG_BLACK,
    foreground=FG_TEXT,
    fieldbackground=BG_SURFACE,
    troughcolor=BG_SURFACE,
    bordercolor=BG_BORDER,
    lightcolor=BG_CONTROL,
    darkcolor=BG_BLACK,
    insertcolor=FG_TEXT,
    selectbackground=SEL_BG,
    selectforeground=FG_TEXT,
)
style.configure("TFrame", background=BG_BLACK)
style.configure("TLabel", background=BG_BLACK, foreground=FG_TEXT)
style.configure("TNotebook", background=BG_BLACK, bordercolor=BG_BORDER)
style.configure("TNotebook.Tab", background=BG_SURFACE, foreground=FG_TEXT, padding=(10, 5))
style.map(
    "TNotebook.Tab",
    background=[("selected", BG_BLACK), ("active", BG_CONTROL)],
    foreground=[("selected", FG_TEXT), ("active", FG_TEXT)],
)
style.configure("Treeview", background=BG_BLACK, fieldbackground=BG_BLACK, foreground=FG_TEXT, bordercolor=BG_BORDER)
style.map("Treeview", background=[("selected", SEL_BG)], foreground=[("selected", FG_TEXT)])
style.configure("Treeview.Heading", background=BG_CONTROL, foreground=FG_TEXT, bordercolor=BG_BORDER)
style.map("Treeview.Heading", background=[("active", BG_BORDER)])
style.configure("TButton", background=BG_CONTROL, foreground=FG_TEXT, bordercolor=BG_BORDER)
style.map("TButton", background=[("active", BG_BORDER)])
style.configure("TCombobox", fieldbackground=BG_SURFACE, background=BG_CONTROL, foreground=FG_TEXT, arrowcolor=FG_TEXT)
style.map("TCombobox", fieldbackground=[("readonly", BG_SURFACE)], foreground=[("readonly", FG_TEXT)])
style.configure("TRadiobutton", background=BG_BLACK, foreground=FG_TEXT)
style.map("TRadiobutton", background=[("active", BG_BLACK)], foreground=[("active", FG_TEXT)])
style.configure("Vertical.TScrollbar", background=BG_CONTROL, troughcolor=BG_BLACK, bordercolor=BG_BORDER, arrowcolor=FG_TEXT)
style.configure("Horizontal.TScrollbar", background=BG_CONTROL, troughcolor=BG_BLACK, bordercolor=BG_BORDER, arrowcolor=FG_TEXT)
style.configure("green.Horizontal.TProgressbar", background="#28a745", troughcolor=BG_CONTROL, bordercolor=BG_BORDER, lightcolor="#28a745", darkcolor="#1e7e34")

def send_whatsapp(phone, message):
    """
    Opens WhatsApp with a pre-filled message using the full API link.
    """
    try:
        # 1. Clean the phone number
        clean_phone = "".join(filter(str.isdigit, str(phone)))
        
        # Basic check for India code (91)
        if len(clean_phone) == 10:
            clean_phone = "91" + clean_phone
        
        # 2. Encode the message
        encoded_message = quote(message)
        
        # 3. Construct URL (The Full API version is more reliable)
        url = f"https://api.whatsapp.com/send?phone={clean_phone}&text={encoded_message}"
        
        # 4. Open Browser
        webbrowser.open(url)
        
    except Exception as e:
        messagebox.showerror("Error", f"Could not open WhatsApp: {e}")

def open_price_manager():
    """
    Opens a popup to manage room prices.
    Allows updating single room OR bulk updating by capacity.
    """
    price_popup = tk.Toplevel()
    price_popup.title("Room Price Manager")
    price_popup.geometry("500x400")
    
    # --- UI LAYOUT ---
    
    # 1. List of current prices
    ttk.Label(price_popup, text="Current Room Prices", font=("Arial", 12, "bold")).pack(pady=5)
    
    # We use a Treeview to show the room list
    cols = ("room", "cap", "price")
    price_tree = ttk.Treeview(price_popup, columns=cols, show="headings", height=8)
    price_tree.heading("room", text="Room")
    price_tree.heading("cap", text="Sharing Type")
    price_tree.heading("price", text="Current Price")
    
    price_tree.column("room", width=80, anchor="center")
    price_tree.column("cap", width=100, anchor="center")
    price_tree.column("price", width=100, anchor="center")
    price_tree.pack(padx=10, pady=5)
    
    # Scrollbar for the list
    scrollbar = ttk.Scrollbar(price_popup, orient="vertical", command=price_tree.yview)
    price_tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.place(in_=price_tree, relx=1.0, relheight=1.0, bordermode="outside")

    # Function to fill the list
    def refresh_price_list():
        for item in price_tree.get_children():
            price_tree.delete(item)
        for r in room_config:
            price_tree.insert("", "end", values=(r['room_number'], f"{r['capacity']}-Sharing", f"₹{r.get('price',0)}"))
    
    refresh_price_list()

    # --- ACTION AREA ---
    action_frame = ttk.Frame(price_popup, relief=tk.GROOVE, borderwidth=2)
    action_frame.pack(fill="x", padx=10, pady=10)

    ttk.Label(action_frame, text="Update Prices", font=("Arial", 10, "bold")).pack(pady=5)

    # Input for New Price
    ttk.Label(action_frame, text="New Price per Bed:").pack()
    entry_new_price = tk.Entry(action_frame, width=15)
    entry_new_price.pack(pady=5)

    # BUTTON 1: Update Selected Room Only
    def update_selected():
        selected = price_tree.selection()
        if not selected:
            messagebox.showwarning("Error", "Select a room from the list above.")
            return
        
        try:
            new_price = int(entry_new_price.get())
            # Get room number from selection
            item = price_tree.item(selected)
            room_num = item['values'][0] # First column is room number
            
            # Update Config
            for r in room_config:
                if r['room_number'] == room_num:
                    r['price'] = new_price
                    break
            
            save_room_config(room_config)
            refresh_price_list()
            refresh_dashboard() # Refresh main dashboard stats
            refresh_finance_tab() # Refresh revenue stats
            messagebox.showinfo("Success", f"Room {room_num} price updated to ₹{new_price}")
            
        except ValueError:
            messagebox.showerror("Error", "Price must be a number.")

    tk.Button(action_frame, text="Update Selected Room Only", command=update_selected, bg="#d1e7dd", fg="black").pack(pady=5)

    # BUTTON 2: Bulk Update (The "Sharing Type" feature)
    def update_bulk():
        selected = price_tree.selection()
        if not selected:
            messagebox.showwarning("Error", "Select any room with the Sharing Type you want to update.")
            return
        
        try:
            new_price = int(entry_new_price.get())
            # Get capacity (sharing type) from selection
            item = price_tree.item(selected)
            room_num = item['values'][0]
            
            # Find the capacity of the selected room
            target_capacity = 0
            for r in room_config:
                if r['room_number'] == room_num:
                    target_capacity = r['capacity']
                    break
            
            # Confirmation
            confirm = messagebox.askyesno("Bulk Update", f"Change price to ₹{new_price} for ALL {target_capacity}-Sharing rooms?")
            if not confirm:
                return

            # Update ALL rooms with that capacity
            count = 0
            for r in room_config:
                if r['capacity'] == target_capacity:
                    r['price'] = new_price
                    count += 1
            
            save_room_config(room_config)
            refresh_price_list()
            refresh_dashboard()
            refresh_finance_tab()
            messagebox.showinfo("Success", f"Updated {count} rooms (all {target_capacity}-Sharing) to ₹{new_price}")

        except ValueError:
             messagebox.showerror("Error", "Price must be a number.")

    tk.Button(action_frame, text="Update ALL Rooms of this Sharing Type", command=update_bulk, bg="#fff3cd", fg="black").pack(pady=5)

def handle_reset_month():
    """
    Sets everyone's status to 'Pending' and clears payment mode.
    """
    confirm = messagebox.askyesno(
        "Start New Month?", 
        "Are you sure? This will reset EVERYONE's rent status to 'Pending'."
    )
    
    if confirm:
        global student_list
        for s in student_list:
            s['rent_status'] = "Pending"
            s['payment_mode'] = "-"
            
        save_student_data(student_list)
        refresh_finance_tab()
        messagebox.showinfo("Reset Complete", "All students set to Pending for the new month.")

def handle_mark_paid():
    """
    Opens a popup to select payment mode, then updates the student.
    """
    # 1. Get Selected Item
    selected = rent_table.selection()
    if not selected:
        messagebox.showwarning("Select Student", "Please select a student first.")
        return

    # 2. Get Student Data from the row
    item_values = rent_table.item(selected)['values']
    room_num = item_values[0]
    name = item_values[1]
    
    # 3. Create a Custom Popup Window
    pay_popup = tk.Toplevel()
    pay_popup.title("Payment Mode")
    pay_popup.geometry("300x150")
    
    ttk.Label(pay_popup, text=f"Marking {name} as Paid", font=("Arial", 10, "bold")).pack(pady=10)
    ttk.Label(pay_popup, text="Select Payment Mode:").pack()

    # 4. The Logic Function (Runs when a mode button is clicked)
    def confirm_payment(mode):
        global student_list
        # Find the student in our list and update them
        for s in student_list:
            if s['room_number'] == room_num and s['name'] == name:
                s['rent_status'] = "Paid"
                s['payment_mode'] = mode
                break
        
        # Save and Refresh
        save_student_data(student_list)
        refresh_finance_tab()
        pay_popup.destroy() # Close popup
        messagebox.showinfo("Success", f"Payment recorded via {mode}")

    # 5. The Buttons
    btn_frame = ttk.Frame(pay_popup)
    btn_frame.pack(pady=10)
    
    tk.Button(btn_frame, text="💵 Cash", width=10, command=lambda: confirm_payment("Cash")).pack(side="left", padx=5)
    tk.Button(btn_frame, text="📱 UPI", width=10, command=lambda: confirm_payment("UPI")).pack(side="left", padx=5)

def handle_send_reminder():
    """
    Finds the selected student and opens WhatsApp with a rent reminder.
    Fixed to handle String vs Integer room numbers safely.
    """
    # 1. Get Selection
    selected = rent_table.selection()
    if not selected:
        messagebox.showwarning("Select Student", "Please select a pending student first.")
        return

    # 2. Get Data
    item_values = rent_table.item(selected)['values']
    room_num = item_values[0]
    name = item_values[1]
    status = item_values[3]
    
    if status == "Paid":
        messagebox.showinfo("Info", "This student has already paid!")
        return

    # 3. Find the Phone Number from the main list
    target_phone = ""
    for s in student_list:
        # --- THE FIX IS HERE ---
        # We convert both to strings so "355" equals 355
        if str(s['room_number']) == str(room_num) and s['name'] == name:
            target_phone = s.get('contact', '')
            break
    
    if not target_phone:
        messagebox.showerror("Error", "No contact number found for this student.")
        return

    # 4. Construct Message
    msg = f"Hi {name}, this is a gentle reminder that your rent for Room {room_num} is pending. Please pay at your earliest convenience."
    
    # 5. Send
    send_whatsapp(target_phone, msg)

def handle_delete_student():
    """
    Deletes the selected student.
    Fixes the 'String vs Int' bug and Forces a Reload.
    """
    global student_list
    
    # 1. Get the selected item
    selected_item = student_table.selection()
    
    if not selected_item:
        messagebox.showwarning("No Selection", "Please select a student to delete.")
        return

    # 2. Get the data from that row
    item_data = student_table.item(selected_item)
    values = item_data['values']
    
    # values[0] is Room, values[1] is Name
    raw_room = values[0]
    name_to_delete = values[1]
    
    # --- FIX 1: Ensure Room is an Integer ---
    # The table might give us a string "101", but JSON has int 101.
    try:
        room_to_delete = int(raw_room)
    except ValueError:
        # If it's not a number (like "A1"), keep it as a string
        room_to_delete = str(raw_room)
    
    # 3. Ask for confirmation
    confirm = messagebox.askyesno(
        "Confirm Delete", 
        f"Are you sure you want to delete {name_to_delete} from Room {room_to_delete}?"
    )
    
    if confirm:
        # 4. Call the brain function
        # This updates the JSON and the Excel file
        delete_student(room_to_delete, name_to_delete, student_list)
        
        # --- FIX 2: FORCE RELOAD FROM DISK ---
        # This guarantees memory matches the file exactly
        student_list = load_student_data()
        
        # 5. Refresh UI (ALL TABS)
        refresh_student_list()  # Updates Tab 4
        refresh_dashboard()     # Updates Tab 3 (Colors will change!)
        refresh_finance_tab()   # Updates Tab 5
        
        messagebox.showinfo("Deleted", f"{name_to_delete} has been removed.")

def handle_export_excel():
    """
    Calls the export function and shows a popup message.
    """
    success, message = export_to_excel(student_list)
    if success:
        messagebox.showinfo("Export Success", message)
    else:
        messagebox.showerror("Export Error", message)

def handle_add_student():
    """
    Collects ALL 13 fields and saves the new student.
    Debug Version: Catches all errors and reloads data from disk.
    """
    global student_list 
    
    try:
        # 1. Get data from all entry boxes
        # Make sure these variable names match your Widget Creation code!
        name = entry_name.get()
        dob = entry_dob.get()
        contact = entry_contact.get()
        
        father_name = entry_father_name.get()
        father_no = entry_father_no.get()
        mother_name = entry_mother_name.get()
        mother_no = entry_mother_no.get()
        
        college = entry_college.get()
        hometown = entry_hometown.get()
        address = entry_address.get()
        
        room = entry_room.get()
        advance = entry_advance.get()
        agreement = combo_agreement.get()

        # 3. Check Capacity
        current_occ = get_room_occupancy(room, student_list)
        
        capacity = 0 # <--- THIS LINE WAS LIKELY MISSING
        
        # Loop through config to find the specific room's capacity
        for r in room_config:
            if r['room_number'] == room:
                capacity = r['capacity']
                break
        
        # Now we can safely check it
        if capacity > 0 and current_occ >= capacity:
             add_status_label.pack(pady=5)
             add_status_label.config(text=f"Error: Room {room} is FULL ({current_occ}/{capacity}).", fg="red")
             return
        
        
        # 3. Create the student dictionary
        new_student_data = {
            "room_number": room,
            "name": name,
            "dob": dob,
            "contact": contact,
            "father_name": father_name,
            "father_number": father_no,
            "mother_name": mother_name,
            "mother_number": mother_no,
            "college": college,
            "hometown": hometown,
            "address": address,
            "advance_amount": advance,
            "agreement_submitted": agreement,
            "rent_status": "Pending",
            "payment_mode": "-"
        }
        
        # 4. Save to Database
        # Note: We don't assign the return value here, we reload instead.
        add_new_student(new_student_data, student_list)
        
        # 5. --- FORCE RELOAD (The Fix for Tabs not updating) ---
        # We re-read the file to make sure memory is 100% in sync
        student_list = load_student_data()

        # 6. Success Message
        add_status_label.pack(pady=5)
        add_status_label.config(text=f"Success! {name} added to Room {room}.", fg="green")
        
        # 7. Clear all boxes
        # If the code crashes here, it means a variable name is wrong
        entry_name.delete(0, tk.END)
        entry_dob.delete(0, tk.END)
        entry_contact.delete(0, tk.END)
        entry_father_name.delete(0, tk.END)
        entry_father_no.delete(0, tk.END)
        entry_mother_name.delete(0, tk.END)
        entry_mother_no.delete(0, tk.END)
        entry_college.delete(0, tk.END)
        entry_hometown.delete(0, tk.END)
        entry_address.delete(0, tk.END)
        entry_room.delete(0, tk.END)
        entry_advance.delete(0, tk.END)
        combo_agreement.current(1) 

        # 8. Refresh tabs
        refresh_dashboard()
        refresh_student_list()
        refresh_finance_tab()

    # --- NEW: WhatsApp Welcome Prompt ---
        ask_whatsapp = messagebox.askyesno(
        "Send Welcome Message?", 
        f"Student added successfully.\nDo you want to send a welcome message to {name}?"
    )

        if ask_whatsapp:
            welcome_msg = (
            f"Welcome to our PG, {name}!\n"
            f"Your Room: {room}\n"
            f"We are happy to have you. Let us know if you need anything."
        )
        send_whatsapp(contact, welcome_msg)

    except Exception as e:
        # This will print ANY error to the screen so we know what's wrong
        add_status_label.pack(pady=5)
        add_status_label.config(text=f"Error: {e}", fg="red")
        print(f"DEBUG ERROR: {e}")

def show_room_details(room_number):
    """
    Opens a popup window showing who is in the selected room.
    """
    # 1. Create the Popup Window
    popup = tk.Toplevel()
    popup.title(f"Room {room_number} Details")
    popup.geometry("300x300")
    
    # 2. Find the room's capacity from our config
    # (We loop to find the matching dict)
    room_capacity = 0
    for r in room_config:
        if r['room_number'] == room_number:
            room_capacity = r['capacity']
            break
            
    # 3. Find students currently in this room
    occupants = []
    for student in student_list:
        if student['room_number'] == room_number:
            occupants.append(student)
            
    # 4. Display the info
    ttk.Label(popup, text=f"Room {room_number}", font=("Helvetica", 14, "bold")).pack(pady=10)
    ttk.Label(popup, text=f"Capacity: {room_capacity} Beds").pack()
    
    ttk.Label(popup, text="----------------").pack(pady=5)
    
    # 5. List the Occupants
    if occupants:
        for student in occupants:
            # Create a nice frame for each student
            s_frame = ttk.Frame(popup, relief=tk.GROOVE, borderwidth=1)
            s_frame.pack(fill="x", padx=20, pady=5)
            
            ttk.Label(s_frame, text=f"👤 {student['name']}", font=("Arial", 11, "bold")).pack(anchor="w")
            ttk.Label(s_frame, text=f"📞 {student['contact']}").pack(anchor="w")
    else:
        ttk.Label(popup, text="Empty Room").pack(pady=20)
        
    # 6. Show "Free Beds" count
    free_beds = room_capacity - len(occupants)
    ttk.Label(popup, text=f"\n{free_beds} beds available").pack()

# --- Load Student Data ---
# Load the data into a global variable so all our functions can use it
student_list = load_student_data()
room_config = load_room_config()

# 2. Set the title of the window
app_window.title("PG Student Manager")

# 3. Set the size of the window (width x height)
app_window.geometry("500x400") # 500 pixels wide, 400 pixels high

# -----------------------------------------------
# --- Create the Tabbed Notebook ---
# -----------------------------------------------
notebook = ttk.Notebook(app_window)
notebook.pack(pady=10, expand=True, fill="both")

# Create frames that will be our "pages"
tab2 = ttk.Frame(notebook)
tab3 = ttk.Frame(notebook) # <--- NEW TAB
tab4 = ttk.Frame(notebook)
tab5 = ttk.Frame(notebook)

# Add these frames to the notebook with names
notebook.add(tab2, text="Add New Student")
notebook.add(tab3, text="Room Dashboard") # <--- NEW TAB LABEL
notebook.add(tab4, text="Students List")
notebook.add(tab5, text="Rent")
# -----------------------------------------------
# --- Dashboard Logic (Tab 3) ---
# -----------------------------------------------

# 1. Create a container frame inside Tab 3 to hold the grid
dashboard_frame = ttk.Frame(tab3)
dashboard_frame.pack(pady=20, padx=20, fill="both", expand=True)
# --- Export Button (Top of Dashboard) ---
top_bar = ttk.Frame(dashboard_frame)
top_bar.pack(fill="x", pady=5)

# --- Filter Dropdown ---
ttk.Label(top_bar, text="Filter:").pack(side="left", padx=5)

filter_var = tk.StringVar(value="Show All Rooms") # Stores the current choice
filter_combo = ttk.Combobox(
    master=top_bar, 
    textvariable=filter_var, 
    values=[
        "Show All Rooms", 
        "Available Only"
    ],
    state="readonly",
    width=20
)
filter_combo.pack(side="left", padx=5)

# Magic: Link the dropdown change to the refresh function
# When user picks a new option, run refresh_dashboard automatically
filter_combo.bind("<<ComboboxSelected>>", lambda event: refresh_dashboard())

# --- Price Manager Button ---
btn_price = tk.Button(
master=top_bar,
text="💰 Set Prices",
command=open_price_manager
)
btn_price.pack(side="left", padx=10)

export_btn = tk.Button(
    master=top_bar, 
    text="📥 Download Excel Record",  
    command=handle_export_excel
)
export_btn.pack(side="right") # Put it in the top-right corner

# --- Stats Bar Frame (Fixed Visuals) ---
    # We use 'tk.Frame' (Old style) here to give it a specific background color
stats_frame = tk.Frame(dashboard_frame, bg=BG_BLACK, relief=tk.RAISED, borderwidth=2)
stats_frame.pack(fill="x", pady=10, padx=5)

# 1. Total Capacity Label
lbl_total_capacity = tk.Label(
    stats_frame, 
    text="Total: 0", 
    font=("Arial", 12, "bold"), 
    bg=BG_BLACK, # Match frame background
    fg="white"    # White text
)
# expand=True and fill="x" ensures they share the space equally
lbl_total_capacity.pack(side="left", expand=True, fill="x")

# 2. Occupied Label
lbl_total_occupied = tk.Label(
    stats_frame, 
    text="Occupied: 0", 
    font=("Arial", 12, "bold"), 
    bg=BG_BLACK, 
    fg="#FFD700"  # Gold color for visibility
)
lbl_total_occupied.pack(side="left", expand=True, fill="x")

# 3. Available Label
lbl_total_free = tk.Label(
    stats_frame, 
    text="Available: 0", 
    font=("Arial", 12, "bold"), 
    bg=BG_BLACK, 
    fg="#90EE90"  # Light Green color
)
lbl_total_free.pack(side="left", expand=True, fill="x")

def refresh_dashboard():
    """
    Loops through room_config, checks occupancy, applies FILTERS, and draws cards.
    (Clean version: No AC, No Ground Floor logic)
    """
    # --- A. Calculate & Update Stats ---
    total_beds = 0
    for r in room_config:
        total_beds += r['capacity']
    
    total_students = len(student_list)
    free_beds = total_beds - total_students
    
    lbl_total_capacity.config(text=f"Total Capacity: {total_beds}")
    lbl_total_occupied.config(text=f"Occupied: {total_students}")
    lbl_total_free.config(text=f"Available Beds: {free_beds}")

    # --- B. Clear old widgets ---
    for widget in dashboard_main_frame.winfo_children():
        widget.destroy()

    # --- C. Get Current Filter ---
    current_filter = filter_var.get()
    
    # --- D. Loop through rooms ---
    grid_index = 0 

    for room_data in room_config:
        r_num = room_data['room_number']
        capacity = room_data['capacity']
        
        current_occupancy = get_room_occupancy(r_num, student_list)
        beds_left = capacity - current_occupancy
        
        # --- FILTER LOGIC ---
        # If "Available Only" is selected and room is full (0 beds left), skip it.
        if current_filter == "Available Only" and beds_left == 0:
            continue

        # --- DRAW THE CARD ---
        # Traffic Light Colors
        if beds_left == 0:
            bg_color = "#FF7F7F" # Red (Full)
        elif beds_left == 1:
            bg_color = "#FFD700" # Gold (Almost Full)
        else:
            bg_color = "#90EE90" # Green (Space Available)

        card = tk.Frame(
            master=dashboard_main_frame,
            bg=bg_color,
            relief=tk.RAISED,
            borderwidth=1,
            highlightbackground="white", # Simple white border for everyone
            highlightthickness=2,
            cursor="hand2"
        )
        
        row_num = grid_index // 4
        col_num = grid_index % 4
        
        card.grid(row=row_num, column=col_num, padx=10, pady=10, sticky="nsew", ipadx=10, ipady=10)
        
        grid_index += 1

        # Bindings & Labels
        card.bind("<Button-1>", lambda event, r=r_num: show_room_details(r))

        l1 = tk.Label(card, text=f"Room {r_num}", bg=bg_color, fg="black", font=("Helvetica", 12, "bold"))
        l1.pack()
        l1.bind("<Button-1>", lambda event, r=r_num: show_room_details(r))
        
        status_text = f"{current_occupancy}/{capacity} Beds"
        l2 = tk.Label(card, text=status_text, bg=bg_color, fg="black")
        l2.pack()
        l2.bind("<Button-1>", lambda event, r=r_num: show_room_details(r))

# 2. Create the inner frame that the function uses
dashboard_main_frame = ttk.Frame(dashboard_frame)
dashboard_main_frame.pack()

# 3. Call the function once to draw it immediately
refresh_dashboard()


# -----------------------------------------------
# --- Create the "Add Student" Frame ---
# -----------------------------------------------
# -------------------------------------------------------
    # --- COMPREHENSIVE FORM LAYOUT (Tab 2) ---
    # -------------------------------------------------------
# --- Create the "Add Student" Frame (Tab 2) ---
add_frame = ttk.Frame(master=tab2, relief=tk.RIDGE, borderwidth=2)
add_frame.pack(pady=10, padx=10, fill="x")

add_title_label = ttk.Label(
    master=add_frame,
    text="Add New Student",
    font=("Helvetica", 16)
)
add_title_label.pack(pady=10)

form_frame = ttk.Frame(master=add_frame)
form_frame.pack(pady=5)
# --- LEFT COLUMN: PERSONAL & FAMILY ---
ttk.Label(form_frame, text="--- Personal & Family ---", font=("Arial", 10, "bold")).grid(row=0, column=0, columnspan=2, pady=10)

# 1. Name
ttk.Label(form_frame, text="Student Name:").grid(row=1, column=0, sticky="e", padx=5, pady=2)
entry_name = tk.Entry(form_frame, width=25)
entry_name.grid(row=1, column=1, padx=5, pady=2)

# 2. DOB
ttk.Label(form_frame, text="Date of Birth (DD/MM/YYYY):").grid(row=2, column=0, sticky="e", padx=5, pady=2)
entry_dob = tk.Entry(form_frame, width=25)
entry_dob.grid(row=2, column=1, padx=5, pady=2)

# 3. Contact
ttk.Label(form_frame, text="Student Contact:").grid(row=3, column=0, sticky="e", padx=5, pady=2)
entry_contact = tk.Entry(form_frame, width=25)
entry_contact.grid(row=3, column=1, padx=5, pady=2)

# 4. Father Name
ttk.Label(form_frame, text="Father's Name:").grid(row=4, column=0, sticky="e", padx=5, pady=2)
entry_father_name = tk.Entry(form_frame, width=25)
entry_father_name.grid(row=4, column=1, padx=5, pady=2)

# 5. Father Number
ttk.Label(form_frame, text="Father's Number:").grid(row=5, column=0, sticky="e", padx=5, pady=2)
entry_father_no = tk.Entry(form_frame, width=25)
entry_father_no.grid(row=5, column=1, padx=5, pady=2)

# 6. Mother Name
ttk.Label(form_frame, text="Mother's Name:").grid(row=6, column=0, sticky="e", padx=5, pady=2)
entry_mother_name = tk.Entry(form_frame, width=25)
entry_mother_name.grid(row=6, column=1, padx=5, pady=2)

# 7. Mother Number
ttk.Label(form_frame, text="Mother's Number:").grid(row=7, column=0, sticky="e", padx=5, pady=2)
entry_mother_no = tk.Entry(form_frame, width=25)
entry_mother_no.grid(row=7, column=1, padx=5, pady=2)


# --- RIGHT COLUMN: ACADEMIC & PG DETAILS ---
ttk.Label(form_frame, text="--- Academic & PG Details ---", font=("Arial", 10, "bold")).grid(row=0, column=2, columnspan=2, pady=10)

# 8. College
ttk.Label(form_frame, text="College Studying In:").grid(row=1, column=2, sticky="e", padx=5, pady=2)
entry_college = tk.Entry(form_frame, width=25)
entry_college.grid(row=1, column=3, padx=5, pady=2)

    # 9. Hometown
ttk.Label(form_frame, text="Hometown:").grid(row=2, column=2, sticky="e", padx=5, pady=2)
entry_hometown = tk.Entry(form_frame, width=25)
entry_hometown.grid(row=2, column=3, padx=5, pady=2)

    # 10. Address
ttk.Label(form_frame, text="Residence Address:").grid(row=3, column=2, sticky="e", padx=5, pady=2)
entry_address = tk.Entry(form_frame, width=25)
entry_address.grid(row=3, column=3, padx=5, pady=2)

# 11. Room Number
ttk.Label(form_frame, text="Assign Room No:").grid(row=4, column=2, sticky="e", padx=5, pady=2)
entry_room = tk.Entry(form_frame, width=25)
entry_room.grid(row=4, column=3, padx=5, pady=2)

# 12. Advance Amount
ttk.Label(form_frame, text="Advance Amount (₹):").grid(row=5, column=2, sticky="e", padx=5, pady=2)
entry_advance = tk.Entry(form_frame, width=25)
entry_advance.grid(row=5, column=3, padx=5, pady=2)

# 13. Agreement (Dropdown)
ttk.Label(form_frame, text="Agreement Submitted?").grid(row=6, column=2, sticky="e", padx=5, pady=2)
combo_agreement = ttk.Combobox(form_frame, values=["Yes", "No"], state="readonly", width=22)
combo_agreement.current(1) # Default to "No"
combo_agreement.grid(row=6, column=3, padx=5, pady=2)

# --- SAVE BUTTON ---
add_button = tk.Button(
master=add_frame,
text="💾 Save Student to Database",
bg="#d1e7dd",
fg="black",
font=("Arial", 12, "bold"),
command=handle_add_student
)
add_button.pack(pady=15)
# --- Status Label ---
    # We use tk.Label (Old Style) here because we NEED to use fg="red"/"green"
add_status_label = tk.Label(
    master=add_frame,
    text="",
    font=("Arial", 12, "bold"),
    fg="green",
    bg=BG_BLACK # Pure black background to match theme
)
# -----------------------------------------------
# --- Master List Logic (Tab 4) ---
# -----------------------------------------------

# --- Search Bar Section ---
search_frame = tk.Frame(tab4)
search_frame.pack(fill="x", padx=10, pady=5)

tk.Label(search_frame, text="🔍 Search Student:", font=("Arial", 10, "bold")).pack(side="left")

search_var = tk.StringVar()
entry_search = tk.Entry(search_frame, textvariable=search_var, width=30)
entry_search.pack(side="left", padx=5)
# Bind typing to the filter function

# We will bind the 'KeyRelease' event later to trigger the search

# 1. Create a container frame
list_frame = ttk.Frame(tab4)
list_frame.pack(fill="both", expand=True, padx=10, pady=10)

# --- Helper Function: View Full Profile Popup ---
def view_full_profile(event):
    """
    Runs when user Double Clicks a row. Shows ALL 13 fields.
    """
    selected_item = student_table.selection()
    if not selected_item:
        return
    
    # Get basic data from the row
    item_values = student_table.item(selected_item)['values']
    room_num = item_values[0]
    name = item_values[1]
    
    # Find the full student object in our list
    target_student = None
    for s in student_list:
        # Match by Room AND Name to be safe
        if str(s['room_number']) == str(room_num) and s['name'] == name:
            target_student = s
            break
    
    if target_student:
        # Create Popup
        profile = tk.Toplevel()
        profile.title(f"Student Profile: {name}")
        profile.geometry("400x550")
        
        tk.Label(profile, text="Student Full Profile", font=("Arial", 14, "bold"), fg="#4da6ff").pack(pady=10)
        
        # Helper to create rows
        def add_row(label, value):
            row_frame = tk.Frame(profile)
            row_frame.pack(fill="x", padx=20, pady=2)
            tk.Label(row_frame, text=label, font=("Arial", 10, "bold"), width=18, anchor="w").pack(side="left")
            tk.Label(row_frame, text=value, font=("Arial", 10), anchor="w").pack(side="left")

        # --- Display Fields ---
        add_row("Name:", target_student.get('name', '-'))
        add_row("Room Number:", str(target_student.get('room_number', '-')))
        add_row("Date of Birth:", target_student.get('dob', '-'))
        
        # --- Custom Row for Contact with WhatsApp Button ---
        contact_frame = tk.Frame(profile)
        contact_frame.pack(fill="x", padx=20, pady=2)
        
        tk.Label(contact_frame, text="Contact:", font=("Arial", 10, "bold"), width=18, anchor="w").pack(side="left")
        
        phone_val = target_student.get('contact', '-')
        tk.Label(contact_frame, text=phone_val, font=("Arial", 10), anchor="w").pack(side="left")
        
        # The Mini WhatsApp Button
        if phone_val and phone_val != "-":
            def quick_msg():
                send_whatsapp(phone_val, f"Hi {name},")
                
            btn_wa = tk.Button(contact_frame, text="💬", font=("Arial", 8), bg="#25D366", fg="white", command=quick_msg)
            btn_wa.pack(side="left", padx=10)
        # ----------------------------------------------------
        
        tk.Frame(profile, height=2, bd=1, relief="sunken").pack(fill="x", padx=10, pady=5) # Separator
        
        add_row("Father's Name:", target_student.get('father_name', '-'))
        add_row("Father's No:", target_student.get('father_number', '-'))
        add_row("Mother's Name:", target_student.get('mother_name', '-'))
        add_row("Mother's No:", target_student.get('mother_number', '-'))
        
        tk.Frame(profile, height=2, bd=1, relief="sunken").pack(fill="x", padx=10, pady=5) # Separator

        add_row("College/Work:", target_student.get('college', '-'))
        add_row("Hometown:", target_student.get('hometown', '-'))
        add_row("Address:", target_student.get('address', '-'))
        
        tk.Frame(profile, height=2, bd=1, relief="sunken").pack(fill="x", padx=10, pady=5) # Separator

        add_row("Advance Paid:", f"₹{target_student.get('advance_amount', '-')}")
        add_row("Agreement:", target_student.get('agreement_submitted', 'No'))

# 2. Define the Columns (Summary View)
columns = ("room", "name", "contact", "college")

# 3. Create the Treeview Widget
student_table = ttk.Treeview(
    master=list_frame, 
    columns=columns, 
    show="headings"
)

# 4. Define the Headings
student_table.heading("room", text="Room")
student_table.heading("name", text="Student Name")
student_table.heading("contact", text="Contact")
student_table.heading("college", text="College")

# 5. Tweak Column Widths
student_table.column("room", width=60, anchor="center")
student_table.column("name", width=150)
student_table.column("contact", width=100)
student_table.column("college", width=150)

# 6. Add a Scrollbar
scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=student_table.yview)
student_table.configure(yscrollcommand=scrollbar.set)

# 7. Pack the Table and Scrollbar
scrollbar.pack(side="right", fill="y")
student_table.pack(side="left", fill="both", expand=True)

# 8. Bind Double Click
student_table.bind("<Double-1>", view_full_profile)

# 9. Instruction Label
ttk.Label(list_frame, text="💡 Tip: Double-click a student to view full details").pack(pady=2)

# 10. THE DELETE BUTTON
delete_btn = tk.Button(
    master=list_frame,
    text="🗑️ Delete Selected Student",
    bg="#ffcccc", # Light red background
    fg="red",
    command=handle_delete_student
)
delete_btn.pack(pady=5, fill="x")

# -----------------------------------------------
# --- Refresh Logic for Tab 4 ---
# -----------------------------------------------
def refresh_student_list(event=None):
    """
    Clears the table and refills it.
    If text is in the Search Box, it filters the results!
    """
    # 1. Clear the table
    for row_id in student_table.get_children():
        student_table.delete(row_id)
        
    # 2. Get Search Query (Convert to lower case for smart comparison)
    query = search_var.get().lower()
    
    # 3. Insert data (with Filter)
    for student in student_list:
        # Check if query matches Name OR Room OR Contact
        s_name = student.get('name', '').lower()
        s_room = str(student.get('room_number', ''))
        s_contact = student.get('contact', '')
        
        # If query is empty, OR if query is found in name/room/contact
        if query == "" or query in s_name or query in s_room or query in s_contact:
            student_table.insert(
                parent="", 
                index="end", 
                values=(
                    student.get('room_number', '-'),
                    student.get('name', '-'),
                    student.get('contact', '-'),
                    student.get('college', '-')
                )
            )
entry_search.bind("<KeyRelease>", refresh_student_list)
# -----------------------------------------------
# --- Finance Tab Logic (Tab 5) ---
# -----------------------------------------------

# 1. Financial Overview Frame (The Graph)
finance_frame = ttk.Frame(tab5, relief=tk.RIDGE, borderwidth=2)
finance_frame.pack(fill="x", padx=10, pady=10)

ttk.Label(finance_frame, text="Monthly Revenue Tracker", font=("Arial", 14, "bold")).pack(pady=5)

# Labels for the amounts
stats_container = ttk.Frame(finance_frame)
stats_container.pack(fill="x", padx=20)

lbl_collected = ttk.Label(stats_container, text="Collected: ₹0", font=("Arial", 12))
lbl_collected.pack(side="left")

lbl_potential = ttk.Label(stats_container, text="Potential: ₹0", font=("Arial", 12))
lbl_potential.pack(side="right")

# The Progress Bar (The Visual Graph)
# Uses "green.Horizontal.TProgressbar" configured at the top of the file
revenue_progress = ttk.Progressbar(
    finance_frame, 
    orient="horizontal", 
    length=100, 
    mode="determinate", 
    style="green.Horizontal.TProgressbar"
)
revenue_progress.pack(fill="x", padx=20, pady=10)

# 2. The Rent List Table
# ERROR FIX: Changed "rent_due" to "rent" to match the lines below
rent_cols = ("room", "name","status", "mode") 
rent_table = ttk.Treeview(tab5, columns=rent_cols, show="headings")

# Define Headings
rent_table.heading("room", text="Room")
rent_table.heading("name", text="Student Name")
rent_table.heading("status", text="Rent Status")
rent_table.heading("mode", text="Payment Mode")

# Define Columns Widths
rent_table.column("room", width=60, anchor="center")
rent_table.column("name", width=150)
rent_table.column("status", width=100, anchor="center")
rent_table.column("mode", width=100, anchor="center")

rent_table.pack(fill="both", expand=True, padx=10, pady=10)

# --- Action Buttons ---
action_frame = ttk.Frame(tab5)
action_frame.pack(fill="x", pady=10, padx=10)

# Mark Paid Button
btn_mark_paid = tk.Button(
    action_frame, 
    text="✅ Mark Selected as Paid", 
    bg="#d1e7dd", # Greenish
    fg="black",
    font=("Arial", 11),
    command=handle_mark_paid
)
btn_mark_paid.pack(side="left", expand=True, fill="x", padx=5)

# WhatsApp Reminder Button
btn_remind = tk.Button(
    action_frame, 
    text="💬 Send Reminder", 
    bg="#fff3cd", # Light Orange
    fg="black",
    font=("Arial", 11),
    command=handle_send_reminder
)
btn_remind.pack(side="left", expand=True, fill="x", padx=5)

# Reset Month Button
btn_reset = tk.Button(
    action_frame, 
    text="🔄 Start New Month (Reset All)", 
    bg="#f8d7da", # Reddish
    fg="black",
    font=("Arial", 11),
    command=handle_reset_month
)
btn_reset.pack(side="right", expand=True, fill="x", padx=5)

# 3. Define "Tags" for Color Coding
# Rows tagged 'paid' will be dark green, 'pending' will be dark red
rent_table.tag_configure("paid", background="#143326", foreground="white")      # Dark Green
rent_table.tag_configure("pending", background="#3b1519", foreground="white")   # Dark Red

def refresh_finance_tab():
    """
    Calculates totals and updates the Rent Tracker.
    """
    # 1. Update the Graph and Labels
    # Call the math function from main.py
    total_potential, total_collected = calculate_financials(student_list, room_config)
    
    # Update Text
    lbl_collected.config(text=f"Collected: ₹{total_collected}")
    lbl_potential.config(text=f"Total Potential: ₹{total_potential}")
    
    # Update Progress Bar (Percentage)
    if total_potential > 0:
        percent = (total_collected / total_potential) * 100
    else:
        percent = 0
    revenue_progress['value'] = percent

    # 2. Update the Table
    # Clear old data
    for row in rent_table.get_children():
        rent_table.delete(row)
        
    # Add new data
    for student in student_list:
        status = student.get("rent_status", "Pending")
        mode = student.get("payment_mode", "-")
        
        # Decide which color tag to use
        row_tag = "paid" if status == "Paid" else "pending"
        
        rent_table.insert(
            "", 
            "end", 
            values=(
                student['room_number'],
                student['name'],
                status,
                mode
            ),
            tags=(row_tag,) # Apply the color tag
        )

# Call it once to start
refresh_finance_tab()

# 3. Call it once to fill the list immediately
refresh_student_list()

# -----------------------------------------------
# --- LOGIN SYSTEM ---
# -----------------------------------------------

def start_main_app():
    """Destroys login window and shows main window"""
    login_window.destroy()
    app_window.deiconify() # Show the main window (we hid it earlier)

def check_login(event=None):
    user = entry_user.get()
    pwd = entry_pass.get()
    
    # HARDCODED CREDENTIALS (You can change these!)
    if user == "VIJI" and pwd == "AMMUKUTTY":
        start_main_app()
    else:
        messagebox.showerror("Login Failed", "Invalid Username or Password")

# --- HIDE MAIN APP INITIALLY ---
app_window.withdraw() # Hide the main dashboard

# --- CREATE LOGIN WINDOW ---
login_window = tk.Toplevel()
login_window.title("PG Manager Login")
login_window.geometry("300x200")
# Disable closing the login window without logging in
login_window.protocol("WM_DELETE_WINDOW", lambda: app_window.destroy()) 

tk.Label(login_window, text="🔒 Secure Login", font=("Arial", 14, "bold")).pack(pady=10)

tk.Label(login_window, text="Username:").pack()
entry_user = tk.Entry(login_window)
entry_user.pack()

tk.Label(login_window, text="Password:").pack()
entry_pass = tk.Entry(login_window, show="*") # Hide password
entry_pass.pack()
entry_pass.bind("<Return>", check_login) # Allow pressing Enter

tk.Button(login_window, text="Login", bg="#d1e7dd", fg="black", command=check_login).pack(pady=20)

# Run the Main Loop (This runs both windows)
app_window.mainloop()