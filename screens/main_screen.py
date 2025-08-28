"""
Main dashboard screen for CycleTracker
"""

from kivy.uix.screenmanager import Screen
from kivy.lang import Builder
from kivy.properties import ObjectProperty, StringProperty
from kivy.metrics import dp
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button

# Import database and predictor
from models.database import db_manager
from models.predictor import CyclePredictor

Builder.load_string('''
<MainScreen>:
    app: app
    BoxLayout:
        orientation: 'vertical'
        padding: dp(10)
        spacing: dp(10)
        
        # Header
        BoxLayout:
            size_hint_y: None
            height: dp(50)
            Label:
                text: 'CycleTracker'
                font_size: '20sp'
                color: 0.8, 0.2, 0.6, 1  # Pink color
            Button:
                text: 'Profile'
                size_hint_x: None
                width: dp(80)
                on_press: root.manager.current = 'profile'
        
        # Cycle info display
        BoxLayout:
            orientation: 'vertical'
            spacing: dp(10)
            canvas.before:
                Color:
                    rgba: 0.95, 0.95, 0.95, 1
                RoundedRectangle:
                    pos: self.pos
                    size: self.size
                    radius: [dp(10),]
            
            Label:
                text: 'Your Cycle Information'
                size_hint_y: None
                height: dp(30)
                bold: True
                
            Label:
                id: cycle_info
                text: root.cycle_info_text
                text_size: self.width, None
                size_hint_y: None
                height: self.texture_size[1]
                
        # Navigation buttons
        GridLayout:
            cols: 2
            spacing: dp(10)
            
            Button:
                text: 'Calendar'
                background_color: 0.8, 0.2, 0.6, 1  # Pink color
                on_press: root.manager.current = 'calendar'
                
            Button:
                text: 'Daily Notes'
                background_color: 0.8, 0.2, 0.6, 1  # Pink color
                on_press: root.manager.current = 'notes'
                
            Button:
                text: 'Predictions'
                background_color: 0.8, 0.2, 0.6, 1  # Pink color
                on_press: root.manager.current = 'predictions'
                
            Button:
                text: 'Log Period'
                background_color: 0.2, 0.6, 0.8, 1  # Blue color
                on_press: root.log_period()
''')

class MainScreen(Screen):
    app = ObjectProperty(None)
    cycle_info_text = StringProperty("Loading your cycle information...")
    
    def on_enter(self):
        """Load cycle information when screen is displayed"""
        self.load_cycle_info()
    
    def load_cycle_info(self):
        """Load and display cycle information"""
        if not hasattr(self.app, 'user_id'):
            return
            
        # Get user's cycle data
        cycles = db_manager.get_user_cycles(self.app.user_id)
        
        if not cycles:
            self.cycle_info_text = "No cycle data recorded yet. Start by logging your period dates."
            return
        
        # Use predictor to get insights
        predictor = CyclePredictor(cycles)
        predictions = predictor.predict_next_cycles(1)
        
        if predictions:
            next_cycle = predictions[0]
            self.cycle_info_text = (
                f"Next period: {next_cycle['period_start'].strftime('%B %d, %Y')}\n"
                f"Ovulation: {next_cycle['ovulation_date'].strftime('%B %d, %Y')}\n"
                f"Cycle length: {next_cycle['cycle_length']} days\n"
                f"Confidence: {next_cycle['confidence']}%"
            )
        else:
            # Show latest recorded cycle
            latest_cycle = cycles[0]
            from datetime import datetime
            start_date = datetime.strptime(latest_cycle[1], "%Y-%m-%d").date()
            end_date = datetime.strptime(latest_cycle[2], "%Y-%m-%d").date()
            
            self.cycle_info_text = (
                f"Latest period: {start_date.strftime('%B %d, %Y')} to {end_date.strftime('%B %d, %Y')}\n"
                f"Add more cycles to get predictions"
            )
    
    def log_period(self):
        """Show period logging popup"""
        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        
        # Create input fields
        from kivy.uix.textinput import TextInput
        start_input = TextInput(hint_text='Start date (YYYY-MM-DD)')
        end_input = TextInput(hint_text='End date (YYYY-MM-DD)')
        notes_input = TextInput(hint_text='Notes (optional)')
        
        content.add_widget(start_input)
        content.add_widget(end_input)
        content.add_widget(notes_input)
        
        # Create buttons
        buttons = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        cancel_btn = Button(text='Cancel')
        save_btn = Button(text='Save', background_color=(0.8, 0.2, 0.6, 1))
        
        buttons.add_widget(cancel_btn)
        buttons.add_widget(save_btn)
        content.add_widget(buttons)
        
        popup = Popup(
            title='Log Period',
            content=content,
            size_hint=(0.9, 0.6)
        )
        
        # Bind buttons
        cancel_btn.bind(on_press=popup.dismiss)
        save_btn.bind(on_press=lambda x: self.save_period(
            start_input.text, end_input.text, notes_input.text, popup
        ))
        
        popup.open()
    
    def save_period(self, start_date, end_date, notes, popup):
        """Save period data to database"""
        try:
            from datetime import datetime
            start = datetime.strptime(start_date, "%Y-%m-%d").date()
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
            
            if db_manager.add_cycle(self.app.user_id, start, end, notes):
                popup.dismiss()
                self.show_popup("Period logged successfully!")
                self.load_cycle_info()  # Refresh display
            else:
                self.show_popup("Error saving period data")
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