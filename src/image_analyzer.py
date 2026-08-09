"""
Image analysis module for OCR and hero detection
"""
import easyocr
import cv2
import numpy as np
from PIL import Image
import re
import os
import glob
from hero_data import normalize_map_name, ALL_HEROES
from paths import HERO_PORTRAITS_DIR


class ImageAnalyzer:
    def __init__(self):
        # Initialize EasyOCR reader (English), preferring GPU when available.
        print("Initializing OCR engine...")
        gpu_available = False
        try:
            import torch
            gpu_available = bool(torch.cuda.is_available())
        except Exception:
            gpu_available = False

        if gpu_available:
            try:
                self.reader = easyocr.Reader(['en'], gpu=True)
                print("OCR engine ready (GPU)")
            except Exception as gpu_error:
                print(f"GPU OCR init failed ({gpu_error}); falling back to CPU.")
                self.reader = easyocr.Reader(['en'], gpu=False)
                print("OCR engine ready (CPU)")
        else:
            self.reader = easyocr.Reader(['en'], gpu=False)
            print("OCR engine ready (CPU - CUDA not available)")
        
        # Load hero portrait templates for matching
        self.hero_templates = self._load_hero_templates()
        if self.hero_templates:
            print(f"Loaded {len(self.hero_templates)} hero portrait templates")
        else:
            print("\u26a0\ufe0f No hero portraits found. Run scripts/download_hero_portraits.py first.")
    
    def _load_hero_templates(self):
        """
        Load hero portrait images for template matching
        Returns dict of {hero_name: cv2_image}
        """
        templates = {}
        portraits_dir = str(HERO_PORTRAITS_DIR)
        
        if not os.path.exists(portraits_dir):
            return templates
        
        # Look for image files matching hero names
        for hero in ALL_HEROES:
            # Try different filename variations (handle special characters)
            filename_variations = [
                hero,  # Original name
                hero.replace(": ", "-"),  # Replace ": " with "-" (e.g., "Soldier: 76" -> "Soldier-76")
                hero.replace(": ", " "),  # Replace ": " with space (e.g., "Soldier: 76" -> "Soldier 76")
                hero.replace(":", ""),  # Remove colon (e.g., "Soldier: 76" -> "Soldier 76")
            ]
            
            found = False
            for filename in filename_variations:
                # Try different extensions
                for ext in ['.png', '.jpg', '.jpeg', '.webp']:
                    pattern = os.path.join(portraits_dir, f"{filename}{ext}")
                    files = glob.glob(pattern)
                    if files:
                        try:
                            # Load image in grayscale for template matching
                            template = cv2.imread(files[0], cv2.IMREAD_GRAYSCALE)
                            if template is not None:
                                templates[hero] = template
                                found = True
                                break
                        except Exception as e:
                            print(f"\u26a0\ufe0f Failed to load portrait for {hero}: {e}")
                if found:
                    break
        
        return templates
    
    def extract_text(self, image):
        """
        Extract text from image using OCR
        Returns list of detected text strings
        """
        # Convert PIL Image to numpy array if needed
        if isinstance(image, Image.Image):
            image = np.array(image)
        
        # Perform OCR
        results = self.reader.readtext(image)
        
        # Extract just the text (results are tuples of bbox, text, confidence)
        texts = [result[1] for result in results if result[2] > 0.3]  # Filter by confidence
        return texts
    
    def detect_map_name(self, map_region_image):
        """
        Detect map name from the cropped map region
        Returns normalized map name or None
        """
        # Preprocess image for better OCR
        preprocessed = self.preprocess_for_ocr(map_region_image)
        
        # Try OCR on both original and preprocessed
        texts = self.extract_text(map_region_image)
        texts_preprocessed = self.extract_text(preprocessed)
        
        # Combine results
        all_texts = texts + texts_preprocessed
        
        # Filter out pure numbers, short strings, and common game UI text
        ignore_words = {'HYBRID', 'ESCORT', 'CONTROL', 'PUSH', 'BAN', 'HEROES', 'ROLE', 'QUEUE'}
        filtered_texts = []
        for text in all_texts:
            # Clean up the text
            cleaned = text.strip()
            # Skip if it's empty, too short, or just numbers
            if len(cleaned) < 3 or cleaned.isdigit():
                continue
            # Skip if it's mostly numbers (like "08", "18", etc)
            if sum(c.isdigit() for c in cleaned) > len(cleaned) * 0.5:
                continue
            # Skip common UI words
            if cleaned.upper() in ignore_words:
                continue
            filtered_texts.append(cleaned)
        
        print(f"Detected map text candidates: {filtered_texts}")
        
        # Try to find map name in detected text
        for text in filtered_texts:
            normalized = normalize_map_name(text)
            # Only accept if it's actually a known map
            from hero_data import MAPS
            if normalized and normalized in MAPS:
                print(f"✓ Matched map: {normalized} (from OCR text: {text})")
                return normalized
        
        # If no direct match, try combined text
        if filtered_texts:
            combined_text = " ".join(filtered_texts)
            normalized = normalize_map_name(combined_text)
            from hero_data import MAPS
            if normalized and normalized in MAPS:
                print(f"✓ Matched map: {normalized} (from combined text: {combined_text})")
                return normalized
        
        print("✗ No valid map name found")
        return None
    
    def detect_picked_heroes(self, team_region_image):
        """
        Detect which heroes are already picked by the team
        
        NOTE: The ban screen shows small hero PORTRAIT ICONS next to each player.
        Reliable detection requires template matching with hero portrait images.
        OCR alone cannot detect heroes from portraits.
        
        This is a placeholder that attempts OCR but will likely return empty.
        For production use, implement template matching with hero images.
        
        Returns list of detected hero names (likely empty with OCR-only)
        """
        import cv2
        import numpy as np
        
        # Try OCR as a fallback, but it won't work well with portraits
        texts = self.extract_text(team_region_image)
        detected_heroes = []
        
        # Check if any hero names appear in text (unlikely from portraits)
        for text in texts:
            cleaned = text.strip()
            # Look for exact hero name matches
            for hero in ALL_HEROES:
                # Check for exact match (case insensitive)
                if cleaned.upper() == hero.upper():
                    if hero not in detected_heroes:
                        detected_heroes.append(hero)
                        print(f"✓ Found hero name in text: {hero}")
        
        # Log result
        if not detected_heroes:
            print(f"ℹ️ No heroes detected from team picks")
            print(f"   Hero portraits require template matching for accurate detection")
            print(f"   Suggestions will show all heroes (none filtered)")
        else:
            print(f"✓ Detected {len(detected_heroes)} team heroes: {', '.join(detected_heroes)}")
        
        return detected_heroes
    
    def _load_hero_templates(self):
        """
        Load hero portrait images for template matching
        Returns dict of {hero_name: (image, mask)}
        Handles transparent backgrounds by creating a mask
        """
        templates = {}
        portraits_dir = str(HERO_PORTRAITS_DIR)
        
        if not os.path.exists(portraits_dir):
            return templates
        
        # Look for image files matching hero names
        for hero in ALL_HEROES:
            # Try different extensions
            for ext in ['.png', '.jpg', '.jpeg', '.webp']:
                # Handle special characters properly in file paths
                filename = f"{hero}{ext}"
                filepath = os.path.join(portraits_dir, filename)
                
                # Check if file exists
                if os.path.exists(filepath):
                    try:
                        # Load image with alpha channel using Unicode path
                        img = cv2.imdecode(np.fromfile(filepath, dtype=np.uint8), cv2.IMREAD_UNCHANGED)
                        if img is not None:
                            # Convert to grayscale
                            if len(img.shape) == 3:
                                if img.shape[2] == 4:  # Has alpha channel
                                    # Extract RGB and alpha
                                    bgr = img[:, :, :3]
                                    alpha = img[:, :, 3]
                                    # Convert BGR to grayscale
                                    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
                                    # Create mask from alpha channel (non-transparent areas)
                                    mask = cv2.threshold(alpha, 10, 255, cv2.THRESH_BINARY)[1]
                                    templates[hero] = (gray, mask)
                                else:  # No alpha, regular RGB
                                    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                                    mask = np.ones(gray.shape, dtype=np.uint8) * 255
                                    templates[hero] = (gray, mask)
                            else:  # Already grayscale
                                mask = np.ones(img.shape, dtype=np.uint8) * 255
                                templates[hero] = (img, mask)
                            break
                    except Exception as e:
                        print(f"⚠️ Failed to load portrait for {hero}: {e}")
        
        return templates
    
    def detect_picked_heroes_advanced(self, team_region_image, confidence_threshold=0.7):
        """
        Advanced hero detection using template matching with portrait images
        
        Args:
            team_region_image: PIL Image of the team selection area
            confidence_threshold: Minimum match confidence (0-1)
        
        Returns:
            List of detected hero names
        """
        if not self.hero_templates:
            print("⚠️ No hero portrait templates loaded")
            print("   Run: python scripts/download_hero_portraits.py")
            return self.detect_picked_heroes(team_region_image)
        
        # Convert PIL to OpenCV format
        team_cv = cv2.cvtColor(np.array(team_region_image), cv2.COLOR_RGB2GRAY)
        
        # Apply preprocessing to improve matching
        # Increase contrast and reduce noise
        team_cv = cv2.equalizeHist(team_cv)
        
        detected_heroes = []
        match_details = []
        
        print(f"\n🔍 Scanning for hero portraits (threshold: {confidence_threshold})...")
        
        for hero, (template, mask) in self.hero_templates.items():
            try:
                # Resize template to multiple scales to handle different icon sizes
                # Hero portraits on ban screen are small, so focus on smaller scales
                scales = [0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5]
                best_match = 0
                best_location = None
                
                for scale in scales:
                    # Resize template and mask
                    width = int(template.shape[1] * scale)
                    height = int(template.shape[0] * scale)
                    
                    if width <= 5 or height <= 5 or width > team_cv.shape[1] or height > team_cv.shape[0]:
                        continue
                    
                    resized_template = cv2.resize(template, (width, height))
                    resized_mask = cv2.resize(mask, (width, height))
                    
                    # Template matching with mask (ignores transparent areas)
                    result = cv2.matchTemplate(
                        team_cv, 
                        resized_template, 
                        cv2.TM_CCORR_NORMED,
                        mask=resized_mask
                    )
                    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
                    
                    if max_val > best_match:
                        best_match = max_val
                        best_location = (max_loc, scale)
                
                # Store all matches above threshold for sorting
                if best_match >= confidence_threshold:
                    match_details.append((hero, best_match, best_location))
                
            except Exception as e:
                print(f"  ⚠️ Error matching {hero}: {e}")
        
        # Sort by match confidence and only take top 5 (max team size)
        match_details.sort(key=lambda x: x[1], reverse=True)
        
        # Only accept top 5 matches to avoid false positives
        top_matches = match_details[:5]
        
        for hero, confidence, location in top_matches:
            detected_heroes.append(hero)
            print(f"  ✓ {hero}: {confidence:.2%} match (scale: {location[1]:.2f})")
        
        if detected_heroes:
            print(f"\n✓ Detected {len(detected_heroes)} team heroes via template matching")
        else:
            print(f"\n⚠️ No heroes detected with confidence >= {confidence_threshold:.0%}")
            print(f"   Suggestions will show all heroes (none filtered)")
        
        return detected_heroes
    
    def preprocess_for_ocr(self, image):
        """
        Preprocess image for better OCR results
        """
        # Convert PIL Image to numpy array if needed
        if isinstance(image, Image.Image):
            image = np.array(image)
        
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Apply thresholding to get better contrast
        _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
        
        # Denoise
        denoised = cv2.fastNlMeansDenoising(thresh)
        
        return denoised
    
    def detect_ban_phase(self, full_image):
        """
        Detect if we're currently in the ban phase
        Looks for "BAN HEROES" text
        """
        # Convert PIL Image to numpy array if needed
        if isinstance(full_image, Image.Image):
            full_image = np.array(full_image)
        
        # Check top portion of screen for "BAN HEROES" text
        height, width = full_image.shape[:2]
        top_region = full_image[0:int(height*0.3), :]
        
        texts = self.extract_text(top_region)
        
        for text in texts:
            if "BAN" in text.upper() and "HEROES" in text.upper():
                return True
            if "BAN HEROES" in text.upper():
                return True
        
        return False
    
    def extract_player_names(self, team_region_image):
        """
        Extract player names from team selection area
        Returns list of player names
        """
        texts = self.extract_text(team_region_image)
        
        # Filter out likely hero names and keep likely player names
        player_names = []
        for text in texts:
            # Player names are typically shorter and alphanumeric
            if len(text) >= 3 and len(text) <= 20:
                # Not a hero name
                if text not in ALL_HEROES:
                    player_names.append(text)
        
        return player_names
