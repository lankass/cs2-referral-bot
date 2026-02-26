"""
Переписывание текста в свой стиль
"""
import random
import re


class TextRewriter:
    """Переписывает текст делая его более живым и прикольным"""
    
    # Замены слов на более живые
    WORD_REPLACEMENTS = {
        'разработчики': ['разрабы', 'девелоперы', 'кодеры'],
        'разработчик': ['разраб', 'девелопер', 'кодер'],
        'пользователи': ['юзеры', 'игроки', 'пацаны'],
        'пользователь': ['юзер', 'игрок', 'чел'],
        'обновление': ['апдейт', 'обнова', 'патч'],
        'выпустили': ['запилили', 'выкатили', 'залили'],
        'представили': ['показали', 'выкатили', 'запилили'],
        'анонсировали': ['анонсили', 'заявили', 'сказали'],
        'сообщили': ['рассказали', 'сказали', 'заявили'],
        'опубликовали': ['выложили', 'запостили', 'залили'],
        'доступен': ['можно хватать', 'уже есть', 'доступен'],
        'бесплатно': ['нахаляву', 'на шару', 'бесплатно'],
        'игроки': ['пацаны', 'игроки', 'юзеры'],
        'игрок': ['чел', 'игрок', 'юзер'],
        'компания': ['контора', 'компания', 'фирма'],
        'студия': ['студия', 'контора', 'команда'],
        'проект': ['проект', 'тема', 'штука'],
        'геймплей': ['геймплей', 'игровой процесс', 'игра'],
        'трейлер': ['трейлер', 'ролик', 'видос'],
        'скриншот': ['скрин', 'скриншот', 'картинка'],
        'релиз': ['релиз', 'выход', 'запуск'],
        'версия': ['версия', 'версия', 'билд'],
        'контент': ['контент', 'контент', 'фишки'],
        'функция': ['фича', 'функция', 'штука'],
        'возможность': ['возможность', 'фича', 'штука'],
        'проблема': ['проблема', 'баг', 'косяк'],
        'ошибка': ['баг', 'ошибка', 'косяк'],
        'исправили': ['пофиксили', 'исправили', 'починили'],
        'добавили': ['добавили', 'запилили', 'завезли'],
        'улучшили': ['улучшили', 'апнули', 'прокачали'],
        'изменили': ['поменяли', 'изменили', 'переделали'],
        'удалили': ['вырезали', 'удалили', 'убрали'],
        'показали': ['показали', 'выложили', 'запостили'],
        'продемонстрировали': ['показали', 'продемонстрировали', 'выложили'],
    }
    
    # Приколы для вставки в текст
    JOKES = [
        ' (ну наконец-то)',
        ' (о как)',
        ' (неожиданно)',
        ' (вот это поворот)',
        ' (ну ахуеть теперь)',
        ' (збс)',
        ' (найс)',
        ' (го тестить)',
        ' (интересненько)',
        ' (хм)',
        ' (ну такое)',
        ' (жиза)',
        ' (кек)',
        ' (лол)',
        ' (епта)',
        ' (бля)',
        ' (ебать)',
        ' (пиздец)',
        ' (охуенно)',
        ' (збс же)',
        ' (го)',
        ' (давай)',
    ]
    
    # Эмодзи для разных тем
    EMOJI_MAP = {
        'халява': ['🎁', '💰', '🤑', '💎', '🔥'],
        'обновление': ['🔄', '⚡️', '✨', '🆕', '🔥'],
        'новость': ['📰', '📢', '🗣', '💬', '📣'],
        'игра': ['🎮', '🕹', '👾', '🎯', '🏆'],
        'скин': ['💎', '✨', '🎨', '🔥', '💰'],
        'турнир': ['🏆', '🥇', '🎯', '⚔️', '🔥'],
        'баг': ['🐛', '❌', '⚠️', '💀', '😱'],
        'фикс': ['✅', '🔧', '⚙️', '✨', '👌'],
    }
    
    def _get_random_replacement(self, word: str) -> str:
        """Получить случайную замену для слова"""
        word_lower = word.lower()
        if word_lower in self.WORD_REPLACEMENTS:
            replacement = random.choice(self.WORD_REPLACEMENTS[word_lower])
            # Сохраняем регистр первой буквы
            if word[0].isupper():
                replacement = replacement.capitalize()
            return replacement
        return word
    
    def _add_random_joke(self, sentence: str, probability: float = 0.3) -> str:
        """Добавить случайный прикол в конец предложения"""
        if random.random() < probability:
            joke = random.choice(self.JOKES)
            # Вставляем перед точкой/восклицательным знаком
            sentence = re.sub(r'([.!?])$', f'{joke}\\1', sentence)
        return sentence
    
    def _get_emoji_for_text(self, text: str) -> str:
        """Подобрать эмодзи для текста"""
        text_lower = text.lower()
        
        for theme, emojis in self.EMOJI_MAP.items():
            if theme in text_lower:
                return random.choice(emojis)
        
        # Дефолтные эмодзи
        return random.choice(['🔥', '⚡️', '💯', '👀', '🎯'])
    
    def rewrite_text(self, text: str, add_jokes: bool = True) -> str:
        """Переписать текст в свой стиль БЕЗ ИЗМЕНЕНИЯ ФАКТОВ
        
        ВАЖНО: Сохраняем HTML теги (ссылки, жирный текст и т.д.)
        """
        if not text:
            return text
        
        # Защищаем HTML теги от изменений
        html_tags = []
        def save_html(match):
            html_tags.append(match.group(0))
            return f"__HTML_{len(html_tags)-1}__"
        
        # Сохраняем HTML теги
        text = re.sub(r'<[^>]+>', save_html, text)
        
        # Разбиваем на предложения
        sentences = re.split(r'([.!?]\s+)', text)
        
        result = []
        for i, part in enumerate(sentences):
            if i % 2 == 0:  # Это предложение, не разделитель
                # Заменяем ТОЛЬКО стилистические слова, НЕ факты
                words = part.split()
                new_words = []
                for word in words:
                    # Пропускаем плейсхолдеры HTML
                    if '__HTML_' in word:
                        new_words.append(word)
                        continue
                    
                    # Сохраняем знаки препинания и дефисы
                    # Обрабатываем слова с дефисами отдельно (из-за, кто-то и т.д.)
                    if '-' in word and not word.startswith('-') and not word.endswith('-'):
                        # Это составное слово с дефисом - не трогаем
                        new_words.append(word)
                        continue
                    
                    match = re.match(r'(\W*)([\w-]+)(\W*)', word)
                    if match:
                        prefix, core, suffix = match.groups()
                        # Заменяем только если это НЕ число, НЕ имя собственное, НЕ название
                        if not core.isdigit() and not (core[0].isupper() if core else False):
                            new_core = self._get_random_replacement(core)
                            new_words.append(f"{prefix}{new_core}{suffix}")
                        else:
                            # Оставляем как есть (это факт)
                            new_words.append(word)
                    else:
                        new_words.append(word)
                
                sentence = ' '.join(new_words)
                
                # Добавляем приколы ТОЛЬКО в конце, не меняя смысл
                if add_jokes and len(sentence) > 20:
                    sentence = self._add_random_joke(sentence, probability=0.2)  # Реже добавляем
                
                result.append(sentence)
            else:
                result.append(part)
        
        text = ''.join(result)
        
        # Восстанавливаем HTML теги
        for i, tag in enumerate(html_tags):
            text = text.replace(f"__HTML_{i}__", tag)
        
        return text
    
    def rewrite_title(self, title: str) -> str:
        """Переписать заголовок"""
        # Убираем лишние кавычки и скобки
        title = re.sub(r'[«»""]', '', title)
        
        # Заменяем слова
        title = self.rewrite_text(title, add_jokes=False)
        
        # Добавляем эмодзи в начало
        emoji = self._get_emoji_for_text(title)
        
        return f"{emoji} {title}"
    
    def make_casual_intro(self) -> str:
        """Сделать случайное вступление"""
        intros = [
            "Короче, ",
            "Слушай, ",
            "Эй, ",
            "Бля, ",
            "Ну все, ",
            "Епта, ",
            "Смотри, ",
            "Значит так, ",
            "Ну что, ",
            "Окей, ",
            "Так, ",
            "Ну и ",
            "Ахуеть, ",
            "Пиздец, ",
            "Збс, ",
        ]
        return random.choice(intros)
    
    def make_casual_ending(self) -> str:
        """Сделать случайную концовку"""
        endings = [
            "\n\nВ общем, го тестить! 🔥",
            "\n\nНу как-то так 🤷‍♂️",
            "\n\nВот такие дела 😎",
            "\n\nЗбс же? 💪",
            "\n\nГо обсуждать! 💬",
            "\n\nЧо думаете? 🤔",
            "\n\nНайс, да? 👌",
            "\n\nВот это тема! 🔥",
            "\n\nИнтересненько 👀",
            "\n\nНу епта 🤯",
            "\n\nКек 😂",
            "\n\nПиздато же! 💯",
            "\n\nВот это я понимаю! 🎯",
            "\n\nРеспект! 🙌",
            "\n\nОхуенно! 🔥",
        ]
        return random.choice(endings)
    
    def format_post(self, title: str, text: str, add_intro: bool = True, add_ending: bool = True) -> str:
        """Отформатировать пост целиком БЕЗ ИЗМЕНЕНИЯ ФАКТОВ
        
        ВАЖНО: title и text могут уже содержать HTML ссылки (<a href="...">...</a>)
        Не трогаем их при переписывании!
        """
        # Переписываем заголовок (только стиль, сохраняем HTML)
        new_title = self.rewrite_title(title)
        
        # Переписываем текст (только стиль, факты и HTML ссылки остаются)
        new_text = self.rewrite_text(text, add_jokes=True)
        
        # РАЗБИВАЕМ НА АБЗАЦЫ И ТЕЗИСЫ
        new_text = self._format_readable(new_text)
        
        # Собираем пост
        result = f"<b>{new_title}</b>\n\n"
        
        # Вступление добавляем реже
        if add_intro and random.random() < 0.3:  # 30% шанс
            result += self.make_casual_intro()
        
        result += new_text
        
        # Концовку добавляем реже
        if add_ending and random.random() < 0.3:  # 30% шанс
            result += self.make_casual_ending()
        
        return result
    
    def _format_readable(self, text: str) -> str:
        """Разбить текст на читаемые абзацы и тезисы"""
        if not text:
            return text
        
        # Разбиваем на предложения
        sentences = re.split(r'([.!?]+\s+)', text)
        
        # Собираем предложения обратно
        full_sentences = []
        for i in range(0, len(sentences) - 1, 2):
            sentence = sentences[i] + (sentences[i + 1] if i + 1 < len(sentences) else '')
            sentence = sentence.strip()
            if sentence:
                full_sentences.append(sentence)
        
        if not full_sentences:
            return text
        
        # Если предложений мало (1-2) - оставляем как есть
        if len(full_sentences) <= 2:
            return text
        
        # Если предложений 3-4 - делаем абзацы
        if len(full_sentences) <= 4:
            # Разбиваем на 2 абзаца
            mid = len(full_sentences) // 2
            paragraph1 = ' '.join(full_sentences[:mid])
            paragraph2 = ' '.join(full_sentences[mid:])
            return f"{paragraph1}\n\n{paragraph2}"
        
        # Если предложений много (5+) - делаем тезисы
        result = []
        
        # Первое предложение - вступление
        result.append(full_sentences[0])
        result.append("")  # Пустая строка
        
        # Остальные - тезисами
        for sentence in full_sentences[1:]:
            # Убираем лишние пробелы
            sentence = sentence.strip()
            
            # Добавляем тезис с буллетом
            result.append(f"• {sentence}")
        
        return '\n'.join(result)


# Глобальный экземпляр
text_rewriter = TextRewriter()
