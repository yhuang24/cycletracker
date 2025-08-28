"""
Profile screen for CycleTracker with subscription features
"""

from kivy.uix.screenmanager import Screen
from kivy.lang import Builder
from kivy.properties import ObjectProperty
from kivy.metrics import dp
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from datetime import date, datetime

# Import database
from models.database import db_manager

Builder.load_string('''
<ProfileScreen>:
    app: app
    ScrollView:
        BoxLayout:
            orientation: 'vertical'
            padding: dp(10)
            spacing: dp(15)
            size_hint_y: None
            height: dp(800)  # Adjust as needed
            
            Label:
                text: 'User Profile'
                font_size: '20sp'
                size_hint_y: None
                height: dp(50)
                color: 0.8, 0.2, 0.6, 1  # Pink color
            
            # User info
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
                    text: 'Account Information'
                    bold: True
                    size_hint_y: None
                    height: dp(30)
                    
                Label:
                    id: username_label
                    text: 'Username: '
                    halign: 'left'
                    text_size: self.size
                    valign: 'middle'
                    
                Label:
                    id: email_label
                    text: 'Email: '
                    halign: 'left'
                    text_size: self.size
                    valign: 'middle'
                    
                Label:
                    id: subscription_label
                    text: 'Subscription: '
                    halign: 'left'
                    text_size: self.size
                    valign: 'middle'
            
            # Subscription options
            BoxLayout:
                orientation: 'vertical'
                spacing: dp(10)
                
                Label:
                    text: 'Subscription Plans'
                    font_size: '18sp'
                    size_hint_y: None
                    height: dp(40)
                    color: 0.2, 0.6, 0.8, 1  # Blue color
                
                Button:
                    text: 'Free Plan - Basic features'
                    size_hint_y: None
                    height: dp(50)
                    background_color: 0.2, 0.8, 0.2, 1  # Green
                    on_press: root.select_plan('free')
                    
                Button:
                    text: 'Premium Plan - $4.99/month - Advanced predictions & insights'
                    size_hint_y: None
                    height: dp(50)
                    background_color: 1, 0.8, 0, 1  # Yellow
                    on_press: root.select_plan('premium')
                    
                Button:
                    text: 'Premium Plus - $29.99/year - All features + personalized health reports'
                    size_hint_y: None
                    height: dp(50)
                    background_color: 1, 0.6, 0, 1  # Orange
                    on_press: root.select_plan('premium_plus')
            
            # Navigation
            BoxLayout:
                size_hint_y: None
                height: dp(50)
                spacing: dp(10)
                
                Button:
                    text: 'Back'
                    on_press: root.manager.current = 'main'
                    
                Button:
                    text: 'Logout'
                    background_color: 0.8, 0.2, 0.2, 1  # Red
                    on_press: root.logout()
''')

class ProfileScreen(Screen):
    app = ObjectProperty(None)
    
    def on_enter(self):
        """Load profile when screen is displayed"""
        self.load_profile()
    
    def load_profile(self):
        """Load and display user profile"""
        if not hasattr(self.app, 'user_id'):
            return
            
        # Update labels with user info
        self.ids.username_label.text = f"Username: {self.app.username}"
        self.ids.email_label.text = f"Email: {self.app.email}"
        self.ids.subscription_label.text = f"Subscription: {self.app.subscription_type.title()}"
        
        # Check if subscription has expired
        if self.app.subscription_expiry:
            expiry_date = datetime.strptime(self.app.subscription_expiry, "%Y-%m-%d %H:%M:%S").date()
            if expiry_date < date.today():
                self.ids.subscription_label.text += " (Expired)"
    
    def select_plan(self, plan_type):
        """Handle plan selection"""
        if plan_type == 'free':
            self.show_popup("You are already on the free plan!")
            return
            
        # In a real app, this would integrate with a payment system
        # For this demo, we'll just update the subscription
        plan_names = {
            'premium': 'Premium',
            'premium_plus': 'Premium Plus'
        }
        
        # Set expiry to 1 year from now for demo purposes
        expiry_date = date.today().replace(year=date.today().year + 1)
        
        if db_manager.update_subscription(self.app.user_id, plan_type, expiry_date):
            # Update app data
            self.app.subscription_type = plan_type
            self.app.subscription_expiry = expiry_date.strftime("%Y-%m-%d %H:%M:%S")
            self.load_profile()  # Refresh display
            self.show_popup(f"Subscribed to {plan_names[plan_type]} plan successfully!")
        else:
            self.show_popup("Error updating subscription")
    
    def logout(self):
        """Handle logout"""
        # Clear app user data
        if hasattr(self.app, 'user_id'):
            delattr(self.app, 'user_id')
        if hasattr(self.app, 'username'):
            delattr(self.app, 'username')
        if hasattr(self.app, 'email'):
            delattr(self.app, 'email')
        if hasattr(self.app, 'subscription_type'):
            delattr(self.app, 'subscription_type')
        if hasattr(self.app, 'subscription_expiry'):
            delattr(self.app, 'subscription_expiry')
        
        # Go to login screen
        self.manager.current = 'login'
    
    def show_popup(self, message):
        """Show message popup"""
        popup = Popup(
            title='Message',
            content=Label(text=message),
            size_hint=(0.8, 0.3)
        )
        popup.open()