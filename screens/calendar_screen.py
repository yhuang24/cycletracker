"""
Calendar screen for CycleTracker
"""

from kivy.uix.screenmanager import Screen
from kivy.lang import Builder
from kivy.properties import ObjectProperty
from kivy.metrics import dp
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.textinput import TextInput
import calendar
from datetime import date, datetime

# Import database
from models.database import db_manager

Builder.load_string('''
<CalendarScreen>:
    app: app
    BoxLayout:
        orientation: 'vertical'
        padding: dp(10)
        spacing: dp(10)
        
        # Header with navigation
        BoxLayout:
            size_hint_y: None
            height: dp(50)
            spacing: dp(10)
            
            Button:
                text: '<'
                size_hint_x: None
                width: dp(40)
                on_press: root.previous_month()
                
            Label:
                id: month_year_label
                text: ''
                bold: True
                
            Button:
                text: '>'
                size_hint_x: None
                width: dp(40)
                on_press: root.next_month()
                
            Button:
                text: 'Today'
                size_hint_x: None
                width: dp(60)
                on_press: root.go_to_today()
        
        # Weekday headers
        GridLayout:
            id: weekday_headers
            rows: 1
            cols: 7
            size_hint_y: None
            height: dp(30)
        
        # Calendar grid
        GridLayout:
            id: calendar_grid
            cols: 7
            spacing: dp(2)
        
        # Bottom navigation
        BoxLayout:
            size_hint_y: None
            height: dp(50)
            spacing: dp(10)
            
            Button:
                text: 'Back'
                on_press: root.manager.current = 'main'
                
            Button:
                text: 'Add Cycle'
                background_color: 0.2, 0.6, 0.8, 1
                on_press: root.add_cycle_popup()
''')

class CalendarScreen(Screen):
    app = ObjectProperty(None)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_year = date.today().year
        self.current_month = date.today().month
        self.selected_date = date.today()
        
        # Create weekday headers
        weekdays = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
        for day in weekdays:
            label = Label(text=day, bold=True)
            self.ids.weekday_headers.add_widget(label)
    
    def on_enter(self):
        """Refresh calendar when screen is displayed"""
        self.update_calendar()
    
    def update_calendar(self):
        """Update calendar display"""
        # Update month/year label
        self.ids.month_year_label.text = f"{calendar.month_name[self.current_month]} {self.current_year}"
        
        # Clear existing calendar grid
        self.ids.calendar_grid.clear_widgets()
        
        # Get user's cycle data for this month
        cycles = self.get_cycles_for_month(self.current_year, self.current_month)
        
        # Get first day of month and number of days
        first_day = date(self.current_year, self.current_month, 1)
        first_weekday = first_day.weekday()  # 0=Monday, 6=Sunday
        num_days = calendar.monthrange(self.current_year, self.current_month)[1]
        
        # Add empty cells for days before the first day of the month
        for i in range(first_weekday):
            self.ids.calendar_grid.add_widget(Label(text=''))
        
        # Add days of the month
        for day in range(1, num_days + 1):
            day_date = date(self.current_year, self.current_month, day)
            day_button = Button(
                text=str(day),
                background_color=self.get_day_color(day_date, cycles)
            )
            day_button.bind(on_press=lambda btn, d=day_date: self.day_pressed(d))
            self.ids.calendar_grid.add_widget(day_button)
    
    def get_cycles_for_month(self, year, month):
        """Get cycle data for a specific month"""
        if not hasattr(self.app, 'user_id'):
            return []
            
        # Get all user cycles
        all_cycles = db_manager.get_user_cycles(self.app.user_id)
        
        # Filter cycles that overlap with this month
        month_cycles = []
        for cycle in all_cycles:
            start_date = datetime.strptime(cycle[1], "%Y-%m-%d").date()
            end_date = datetime.strptime(cycle[2], "%Y-%m-%d").date()
            
            # Check if cycle overlaps with this month
            cycle_month_start = date(year, month, 1)
            cycle_month_end = date(year, month, calendar.monthrange(year, month)[1])
            
            if start_date <= cycle_month_end and end_date >= cycle_month_start:
                month_cycles.append((start_date, end_date))
        
        return month_cycles
    
    def get_day_color(self, day_date, cycles):
        """Get appropriate color for a day based on cycle data"""
        today = date.today()
        
        # Check if this day is in any cycle
        for start_date, end_date in cycles:
            if start_date <= day_date <= end_date:
                return (0.8, 0.2, 0.6, 1)  # Pink for period days
        
        # Highlight today
        if day_date == today:
            return (0.2, 0.6, 0.8, 1)  # Blue for today
            
        # Default color
        return (0.9, 0.9, 0.9, 1)
    
    def day_pressed(self, day_date):
        """Handle day press"""
        self.selected_date = day_date
        self.show_day_details(day_date)
    
    def show_day_details(self, day_date):
        """Show details for selected day"""
        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        
        # Date header
        content.add_widget(Label(
            text=f"Details for {day_date.strftime('%B %d, %Y')}",
            bold=True,
            size_hint_y=None,
            height=dp(40)
        ))
        
        # Check if this day is in any cycle
        cycles = self.get_cycles_for_month(day_date.year, day_date.month)
        in_cycle = False
        for start_date, end_date in cycles:
            if start_date <= day_date <= end_date:
                in_cycle = True
                content.add_widget(Label(
                    text=f"Cycle day: {(day_date - start_date).days + 1}",
                    size_hint_y=None,
                    height=dp(30)
                ))
                break
        
        if not in_cycle:
            content.add_widget(Label(
                text="No cycle data for this day",
                size_hint_y=None,
                height=dp(30)
            ))
        
        # Close button
        close_btn = Button(
            text='Close',
            size_hint_y=None,
            height=dp(50),
            background_color=(0.5, 0.5, 0.5, 1)
        )
        content.add_widget(close_btn)
        
        popup = Popup(
            title='',
            content=content,
            size_hint=(0.8, 0.6)
        )
        
        close_btn.bind(on_press=popup.dismiss)
        popup.open()
    
    def previous_month(self):
        """Navigate to previous month"""
        if self.current_month == 1:
            self.current_month = 12
            self.current_year -= 1
        else:
            self.current_month -= 1
        self.update_calendar()
    
    def next_month(self):
        """Navigate to next month"""
        if self.current_month == 12:
            self.current_month = 1
            self.current_year += 1
        else:
            self.current_month += 1
        self.update_calendar()
    
    def go_to_today(self):
        """Go to current month"""
        self.current_year = date.today().year
        self.current_month = date.today().month
        self.update_calendar()
    
    def add_cycle_popup(self):
        """Show popup to add cycle"""
        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        
        # Input fields
        start_input = TextInput(hint_text='Start date (YYYY-MM-DD)')
        end_input = TextInput(hint_text='End date (YYYY-MM-DD)')
        notes_input = TextInput(hint_text='Notes (optional)')
        
        content.add_widget(start_input)
        content.add_widget(end_input)
        content.add_widget(notes_input)
        
        # Buttons
        buttons = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        cancel_btn = Button(text='Cancel')
        save_btn = Button(text='Save', background_color=(0.8, 0.2, 0.6, 1))
        
        buttons.add_widget(cancel_btn)
        buttons.add_widget(save_btn)
        content.add_widget(buttons)
        
        popup = Popup(
            title='Add Cycle',
            content=content,
            size_hint=(0.9, 0.6)
        )
        
        # Bind buttons
        cancel_btn.bind(on_press=popup.dismiss)
        save_btn.bind(on_press=lambda x: self.save_cycle(
            start_input.text, end_input.text, notes_input.text, popup
        ))
        
        popup.open()
    
    def save_cycle(self, start_date, end_date, notes, popup):
        """Save cycle to database"""
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d").date()
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
            
            if start > end:
                self.show_popup("Start date must be before end date")
                return
                
            if db_manager.add_cycle(self.app.user_id, start, end, notes):
                popup.dismiss()
                self.show_popup("Cycle added successfully!")
                self.update_calendar()  # Refresh calendar
            else:
                self.show_popup("Error saving cycle data")
        except ValueError:
            self.show_popup("Please enter dates in YYYY-MM-DD format")
    
    def show_popup(self, message):
        """Show message popup"""
        popup = Popup(
            title='Message',
            content=Label(text=message),
            size_hint=(0.8, 0.3)
        )
        popup.open()