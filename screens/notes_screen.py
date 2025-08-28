"""
Daily notes screen for CycleTracker
"""

from kivy.uix.screenmanager import Screen
from kivy.lang import Builder
from kivy.properties import ObjectProperty
from kivy.metrics import dp
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from datetime import date, datetime, timedelta

# Import database
from models.database import db_manager

Builder.load_string('''
<NotesScreen>:
    app: app
    BoxLayout:
        orientation: 'vertical'
        padding: dp(10)
        spacing: dp(10)
        
        # Header with date navigation
        BoxLayout:
            size_hint_y: None
            height: dp(50)
            spacing: dp(10)
            
            Button:
                text: '<'
                size_hint_x: None
                width: dp(40)
                on_press: root.previous_day()
                
            Label:
                id: date_label
                text: ''
                bold: True
                
            Button:
                text: '>'
                size_hint_x: None
                width: dp(40)
                on_press: root.next_day()
                
            Button:
                text: 'Today'
                size_hint_x: None
                width: dp(60)
                on_press: root.go_to_today()
        
        # Notes form
        GridLayout:
            cols: 2
            spacing: dp(10)
            padding: dp(10)
            
            Label:
                text: 'Flow Level:'
                halign: 'left'
                text_size: self.size
                valign: 'middle'
                
            BoxLayout:
                spacing: dp(5)
                Button:
                    text: 'Light'
                    group: 'flow'
                    on_press: root.set_flow_level(1)
                Button:
                    text: 'Medium'
                    group: 'flow'
                    on_press: root.set_flow_level(2)
                Button:
                    text: 'Heavy'
                    group: 'flow'
                    on_press: root.set_flow_level(3)
            
            Label:
                text: 'Mood:'
                halign: 'left'
                text_size: self.size
                valign: 'middle'
                
            TextInput:
                id: mood_input
                hint_text: 'How are you feeling?'
                
            Label:
                text: 'Symptoms:'
                halign: 'left'
                text_size: self.size
                valign: 'middle'
                
            TextInput:
                id: symptoms_input
                hint_text: 'Any symptoms?'
                
            Label:
                text: 'Sexual Activity:'
                halign: 'left'
                text_size: self.size
                valign: 'middle'
                
            CheckBox:
                id: sexual_activity_checkbox
                size_hint_x: None
                width: dp(40)
            
            Label:
                text: 'Notes:'
                halign: 'left'
                text_size: self.size
                valign: 'middle'
                
            TextInput:
                id: notes_input
                hint_text: 'Additional notes'
                multiline: True
                height: dp(80)
                size_hint_y: None
        
        # Save button
        Button:
            text: 'Save Notes'
            size_hint_y: None
            height: dp(50)
            background_color: 0.8, 0.2, 0.6, 1
            on_press: root.save_notes()
        
        # Navigation
        BoxLayout:
            size_hint_y: None
            height: dp(50)
            spacing: dp(10)
            
            Button:
                text: 'Back'
                on_press: root.manager.current = 'main'
''')

class NotesScreen(Screen):
    app = ObjectProperty(None)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_date = date.today()
        self.flow_level = None
    
    def on_enter(self):
        """Load notes when screen is displayed"""
        self.update_date_label()
        self.load_notes()
    
    def update_date_label(self):
        """Update date label"""
        self.ids.date_label.text = self.current_date.strftime("%B %d, %Y")
    
    def load_notes(self):
        """Load notes for current date"""
        if not hasattr(self.app, 'user_id'):
            return
            
        # Get notes for current date
        notes_data = db_manager.get_daily_notes(
            self.app.user_id,
            self.current_date,
            self.current_date
        )
        
        if notes_data:
            note = notes_data[0]
            # Set flow level buttons
            self.flow_level = note[1]
            # Set other fields
            self.ids.mood_input.text = note[2] or ""
            self.ids.symptoms_input.text = note[3] or ""
            self.ids.sexual_activity_checkbox.active = bool(note[4])
            self.ids.notes_input.text = note[5] or ""
        else:
            # Clear fields
            self.flow_level = None
            self.ids.mood_input.text = ""
            self.ids.symptoms_input.text = ""
            self.ids.sexual_activity_checkbox.active = False
            self.ids.notes_input.text = ""
    
    def set_flow_level(self, level):
        """Set flow level"""
        self.flow_level = level
    
    def save_notes(self):
        """Save notes to database"""
        if not hasattr(self.app, 'user_id'):
            self.show_popup("Please login first")
            return
            
        # Get values from UI
        mood = self.ids.mood_input.text or None
        symptoms = self.ids.symptoms_input.text or None
        sexual_activity = self.ids.sexual_activity_checkbox.active
        notes = self.ids.notes_input.text or None
        
        # Save to database
        if db_manager.add_daily_note(
            self.app.user_id,
            self.current_date,
            self.flow_level,
            mood,
            symptoms,
            sexual_activity,
            notes
        ):
            self.show_popup("Notes saved successfully!")
        else:
            self.show_popup("Error saving notes")
    
    def previous_day(self):
        """Go to previous day"""
        self.current_date -= timedelta(days=1)
        self.update_date_label()
        self.load_notes()
    
    def next_day(self):
        """Go to next day"""
        self.current_date += timedelta(days=1)
        self.update_date_label()
        self.load_notes()
    
    def go_to_today(self):
        """Go to today"""
        self.current_date = date.today()
        self.update_date_label()
        self.load_notes()
    
    def show_popup(self, message):
        """Show message popup"""
        popup = Popup(
            title='Message',
            content=Label(text=message),
            size_hint=(0.8, 0.3)
        )
        popup.open()