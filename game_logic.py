import json
import random
import os
from datetime import datetime
from paths import resource_path, writable_path

class GameLogic:
    def __init__(self):
        self.questions = []
        self.used_questions = set()
        
        # Game State
        self.current_level = 1
        self.max_levels = 20
        self.skips_remaining = 3
        self.half_half_used = False
        self.lives = 3
        self.max_lives = 3
        self.player_name = ""
        self.questions_correct = 0
        
        # Prêmios conforme a escada da imagem de referência
        self.prizes = [
            1000, 2000, 3000, 4000, 5000,
            6000, 7000, 8000, 9000, 10000,
            20000, 30000, 50000, 100000, 200000,
            300000, 500000, 700000, 900000, 1000000
        ]
        
        self.load_questions()
        
    def load_questions(self):
        path = resource_path(os.path.join("data", "questions.json"))
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                self.questions = json.load(f)
        else:
            self.questions = []

    def get_prize(self, level):
        if level <= 0:
            return 0
        if level > len(self.prizes):
            return self.prizes[-1]
        return self.prizes[level - 1]

    def get_current_prize(self):
        return self.get_prize(self.current_level)

    def get_safe_prize(self):
        # Prize you get if you stop or err
        if self.current_level <= 1:
            return 0
        return self.get_prize(self.current_level - 1) // 2 # Errou perde metade

    def reset_game(self):
        self.current_level = 1
        self.used_questions.clear()
        self.skips_remaining = 3
        self.half_half_used = False
        self.lives = self.max_lives
        self.questions_correct = 0

    def get_next_question(self):
        if self.current_level > self.max_levels:
            return None # You won
            
        # Determine difficulty based on level (1 to 20)
        # 1-7: easy (1)
        # 8-14: medium (2)
        # 15-20: hard (3)
        if self.current_level <= 7:
            diff = 1
        elif self.current_level <= 14:
            diff = 2
        else:
            diff = 3
            
        available = [q for q in self.questions if q['difficulty'] == diff and q['id'] not in self.used_questions]
        
        if not available:
            # Fallback if we run out of questions in a difficulty
            available = [q for q in self.questions if q['id'] not in self.used_questions]
            if not available:
                # If no questions at all, just recycle (shouldn't happen with enough questions)
                self.used_questions.clear()
                available = self.questions
                
        q = random.choice(available)
        self.used_questions.add(q['id'])
        return q

    def check_answer(self, question, answer_index):
        if question['correct_index'] == answer_index:
            self.current_level += 1
            self.questions_correct += 1
            return True
        else:
            self.lives -= 1
            return False

    def is_game_over(self):
        """Retorna True se o jogador perdeu todas as vidas."""
        return self.lives <= 0

    # ── Ranking ──
    def load_ranking(self):
        path = writable_path(os.path.join("data", "ranking.json"))
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return []
        return []

    def save_to_ranking(self):
        ranking = self.load_ranking()
        entry = {
            "name": self.player_name or "Anônimo",
            "score": self.questions_correct,
            "level": self.current_level - 1,
            "prize": self.get_prize(self.current_level - 1) if self.current_level > 1 else 0,
            "date": datetime.now().strftime("%d/%m/%Y %H:%M")
        }
        ranking.append(entry)
        # Ordena por score (maior primeiro), depois por prize
        ranking.sort(key=lambda x: (x.get("score", 0), x.get("prize", 0)), reverse=True)
        # Limita a 50 entradas
        ranking = ranking[:50]
        path = writable_path(os.path.join("data", "ranking.json"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(ranking, f, ensure_ascii=False, indent=2)
        return ranking

    def use_skip(self):
        if self.skips_remaining > 0:
            self.skips_remaining -= 1
            return True
        return False

    def use_half_half(self, question):
        if not self.half_half_used:
            self.half_half_used = True
            
            wrong_indices = [i for i in range(4) if i != question['correct_index']]
            to_remove = random.sample(wrong_indices, 2)
            return to_remove
        return []
