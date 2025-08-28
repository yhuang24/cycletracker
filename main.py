"""
Main application file for CycleTracker
"""

import kivy
from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager
from kivy.core.window import Window

# Import screens
from screens.login_screen import LoginScreen
from screens.signup_screen import SignupScreen
from screens.main_screen import MainScreen
from screens.calendar_screen import CalendarScreen
from screens.notes_screen import NotesScreen
from screens.predictions_screen import PredictionsScreen
from screens.profile_screen import ProfileScreen

# Set default window size for desktop testing
Window.size = (360, 640)  # Mobile phone dimensions

class CycleTrackerApp(App):
    def build(self):
        # Set app title
        self.title = "CycleTracker"
        
        # Create screen manager
        sm = ScreenManager()
        
        # Add screens
        sm.add_widget(LoginScreen(name='login'))
        sm.add_widget(SignupScreen(name='signup'))
        sm.add_widget(MainScreen(name='main'))
        sm.add_widget(CalendarScreen(name='calendar'))
        sm.add_widget(NotesScreen(name='notes'))
        sm.add_widget(PredictionsScreen(name='predictions'))
        sm.add_widget(ProfileScreen(name='profile'))
        
        # Start with login screen
        sm.current = 'login'
        
        return sm

if __name__ == '__main__':
    CycleTrackerApp().run()