"""
Modern theme and styling for the CPU Scheduler Simulator.
Provides a clean, professional look with a dark/light theme toggle.
"""

import tkinter as tk
from tkinter import ttk

class ModernTheme:
    """Manages application theming and styling."""
    
    # Color schemes
    DARK_THEME = {
        'bg': '#1e1e1e',
        'fg': '#e0e0e0',
        'secondary_bg': '#2d2d2d',
        'tertiary_bg': '#3d3d3d',
        'accent': '#007acc',
        'accent_hover': '#005a9e',
        'success': '#4ec9b0',
        'warning': '#ce9178',
        'error': '#f48771',
        'border': '#404040',
        'text': '#d4d4d4',
        'text_secondary': '#858585',
        'canvas_bg': '#252526',
        'treeview_bg': '#252526',
        'treeview_fg': '#cccccc',
        'treeview_selected': '#094771',
    }
    
    LIGHT_THEME = {
        'bg': '#f5f5f5',
        'fg': '#2d2d2d',
        'secondary_bg': '#ffffff',
        'tertiary_bg': '#e8e8e8',
        'accent': '#0078d4',
        'accent_hover': '#005a9e',
        'success': '#107c10',
        'warning': '#f7630c',
        'error': '#e81123',
        'border': '#d1d1d1',
        'text': '#323130',
        'text_secondary': '#605e5c',
        'canvas_bg': '#ffffff',
        'treeview_bg': '#ffffff',
        'treeview_fg': '#323130',
        'treeview_selected': '#cce8ff',
    }
    
    # Process colors (works well in both themes)
    PROCESS_COLORS = [
        '#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8',
        '#F7DC6F', '#BB8FCE', '#85C1E2', '#F8B739', '#52B788',
        '#E63946', '#A8DADC', '#457B9D', '#F1FAEE', '#E76F51',
        '#2A9D8F', '#E9C46A', '#F4A261', '#E76F51', '#264653'
    ]
    
    def __init__(self, root, theme='dark'):
        self.root = root
        self.current_theme = theme
        self.colors = self.DARK_THEME if theme == 'dark' else self.LIGHT_THEME
        
        # Configure ttk styles
        self.style = ttk.Style()
        self.apply_theme()
    
    def apply_theme(self):
        """Apply the current theme to all widgets."""
        c = self.colors
        
        # Configure root window
        self.root.configure(bg=c['bg'])
        
        # Configure ttk theme
        self.style.theme_use('clam')
        
        # Frame styles
        self.style.configure('TFrame', background=c['bg'])
        self.style.configure('Card.TFrame', background=c['secondary_bg'], relief='flat')
        
        # Label styles
        self.style.configure('TLabel', background=c['bg'], foreground=c['fg'], font=('Segoe UI', 10))
        self.style.configure('Title.TLabel', font=('Segoe UI', 14, 'bold'), foreground=c['accent'])
        self.style.configure('Heading.TLabel', font=('Segoe UI', 11, 'bold'), foreground=c['fg'])
        self.style.configure('Secondary.TLabel', font=('Segoe UI', 9), foreground=c['text_secondary'])
        self.style.configure('Stat.TLabel', font=('Segoe UI', 10, 'bold'), foreground=c['success'])
        
        # Button styles
        self.style.configure('TButton', 
                           font=('Segoe UI', 10),
                           borderwidth=0,
                           focuscolor='none',
                           padding=(15, 8))
        self.style.map('TButton',
                      background=[('active', c['accent_hover']), ('!active', c['accent'])],
                      foreground=[('active', 'white'), ('!active', 'white')])
        
        self.style.configure('Accent.TButton',
                           background=c['accent'],
                           foreground='white',
                           font=('Segoe UI', 10, 'bold'))
        self.style.map('Accent.TButton',
                      background=[('active', c['accent_hover']), ('!active', c['accent'])])
        
        self.style.configure('Secondary.TButton',
                           background=c['tertiary_bg'],
                           foreground=c['fg'],
                           font=('Segoe UI', 10))
        self.style.map('Secondary.TButton',
                      background=[('active', c['border']), ('!active', c['tertiary_bg'])])
        
        # Entry styles
        self.style.configure('TEntry',
                           fieldbackground=c['secondary_bg'],
                           foreground=c['fg'],
                           borderwidth=1,
                           relief='flat',
                           insertcolor=c['fg'])
        
        # Combobox styles
        self.style.configure('TCombobox',
                           fieldbackground=c['secondary_bg'],
                           background=c['secondary_bg'],
                           foreground=c['fg'],
                           arrowcolor=c['fg'],
                           borderwidth=1)
        self.style.map('TCombobox',
                      fieldbackground=[('readonly', c['secondary_bg'])],
                      selectbackground=[('readonly', c['secondary_bg'])],
                      selectforeground=[('readonly', c['fg'])])
        
        # Treeview styles
        self.style.configure('Treeview',
                           background=c['treeview_bg'],
                           foreground=c['treeview_fg'],
                           fieldbackground=c['treeview_bg'],
                           borderwidth=0,
                           font=('Segoe UI', 9))
        self.style.configure('Treeview.Heading',
                           background=c['tertiary_bg'],
                           foreground=c['fg'],
                           borderwidth=1,
                           relief='flat',
                           font=('Segoe UI', 10, 'bold'))
        self.style.map('Treeview',
                      background=[('selected', c['treeview_selected'])],
                      foreground=[('selected', c['fg'])])
        
        # LabelFrame styles
        self.style.configure('TLabelframe',
                           background=c['bg'],
                           foreground=c['fg'],
                           borderwidth=1,
                           relief='flat')
        self.style.configure('TLabelframe.Label',
                           background=c['bg'],
                           foreground=c['accent'],
                           font=('Segoe UI', 11, 'bold'))
        
        # Notebook (tab) styles
        self.style.configure('TNotebook',
                           background=c['bg'],
                           borderwidth=0)
        self.style.configure('TNotebook.Tab',
                           background=c['tertiary_bg'],
                           foreground=c['fg'],
                           padding=[20, 10],
                           font=('Segoe UI', 10))
        self.style.map('TNotebook.Tab',
                      background=[('selected', c['accent'])],
                      foreground=[('selected', 'white')],
                      expand=[('selected', [1, 1, 1, 0])])
        
        # Progressbar styles
        self.style.configure('TProgressbar',
                           background=c['accent'],
                           troughcolor=c['tertiary_bg'],
                           borderwidth=0,
                           thickness=20)
    
    def toggle_theme(self):
        """Toggle between dark and light themes."""
        self.current_theme = 'light' if self.current_theme == 'dark' else 'dark'
        self.colors = self.DARK_THEME if self.current_theme == 'dark' else self.LIGHT_THEME
        self.apply_theme()
        return self.current_theme
    
    def get_process_color(self, pid):
        """Get a consistent color for a process ID."""
        return self.PROCESS_COLORS[pid % len(self.PROCESS_COLORS)]
    
    def create_card(self, parent, title=None, **kwargs):
        """Create a styled card frame."""
        card = ttk.Frame(parent, style='Card.TFrame', **kwargs)
        
        if title:
            title_label = ttk.Label(card, text=title, style='Heading.TLabel')
            title_label.pack(anchor='w', padx=15, pady=(10, 5))
            
            # Add separator
            separator = ttk.Separator(card, orient='horizontal')
            separator.pack(fill='x', padx=10, pady=(0, 10))
        
        return card


class ToolTip:
    """Create a tooltip for a given widget."""
    
    def __init__(self, widget, text, theme):
        self.widget = widget
        self.text = text
        self.theme = theme
        self.tooltip = None
        self.widget.bind("<Enter>", self.show_tooltip)
        self.widget.bind("<Leave>", self.hide_tooltip)
    
    def show_tooltip(self, event=None):
        """Display the tooltip."""
        if self.tooltip:
            return
        
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 5
        
        self.tooltip = tk.Toplevel(self.widget)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{x}+{y}")
        
        c = self.theme.colors
        label = tk.Label(self.tooltip,
                        text=self.text,
                        background=c['tertiary_bg'],
                        foreground=c['fg'],
                        relief='solid',
                        borderwidth=1,
                        font=('Segoe UI', 9),
                        padx=8,
                        pady=4)
        label.pack()
    
    def hide_tooltip(self, event=None):
        """Hide the tooltip."""
        if self.tooltip:
            self.tooltip.destroy()
            self.tooltip = None
