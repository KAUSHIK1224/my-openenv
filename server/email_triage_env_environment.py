class EmailTriageEnvEnvironment:
    def __init__(self, task_level="easy"):
        self.task_level = task_level
        self.current_step = 0
        self.max_steps = 5
        self.score = 0.0
        
        self.datasets = {
            "easy": [ 
                {"text": "WINNER! Click here for your free iPhone!", "label": "Spam"},
                {"text": "Hey team, just checking in on the project status.", "label": "Normal"},
                {"text": "Enlarge your bank account instantly!", "label": "Spam"},
                {"text": "Can we reschedule our 1 PM meeting?", "label": "Normal"},
                {"text": "Hot single singles want to chat.", "label": "Spam"}
            ],
            "medium": [ 
                {"text": "SERVER DOWN: The production database is dead!", "label": "Urgent"},
                {"text": "Happy birthday to Sarah in accounting!", "label": "Normal"},
                {"text": "URGENT: Client needs the revised contract by 5 PM.", "label": "Urgent"},
                {"text": "Notes from yesterday's brainstorming session attached.", "label": "Normal"},
                {"text": "CRITICAL: Security breach detected on gateway.", "label": "Urgent"}
            ],
            "hard": [ 
                {"text": "How do I reset my password? Portal broken.", "label": "Support"},
                {"text": "I'd like to purchase 50 enterprise licenses.", "label": "Sales"},
                {"text": "Invest in our new coin before it goes to the moon!!!", "label": "Spam"},
                {"text": "The entire app is returning 500 errors. Fix ASAP.", "label": "Urgent"},
                {"text": "Let's do lunch on Friday.", "label": "Normal"}
            ]
        }
        self.emails = self.datasets.get(self.task_level, self.datasets["easy"])
        
    def reset(self):
        self.current_step = 0
        self.score = 0.0
        return self.state()

    def _get_options(self):
        if self.task_level == "easy": return ["Spam", "Normal"]
        if self.task_level == "medium": return ["Urgent", "Normal"]
        return ["Support", "Sales", "Spam", "Urgent", "Normal"]

    def state(self):
        if self.current_step >= self.max_steps:
            return {"text": "No more emails.", "options": []}
        return {
            "text": self.emails[self.current_step]["text"],
            "options": self._get_options()
        }

    def step(self, action):
        if self.current_step >= self.max_steps:
            return self.state(), 0.0, True, {"current_score": self.score}

        correct_label = self.emails[self.current_step]["label"]
        reward = 0.0
        
        clean_action = str(action).strip().lower()
        if correct_label.lower() in clean_action:
            reward = 0.20
            self.score += reward
            
        self.current_step += 1
        done = self.current_step >= self.max_steps
        
        return self.state(), reward, done, {"current_score": round(self.score, 2)} 