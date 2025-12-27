from googletrans import Translator
from .models import Translation, Editor
import logging
import requests
import json
import os
import traceback
from django.conf import settings

# Set up logging
logger = logging.getLogger(__name__)

def translate_text(text, target_lang):
    """
    Translate text to target language using Google Translate
    """
    if not text:
        return ""
    
    logger.info(f"Starting translation of text: '{text[:100]}...' to language: {target_lang}")
    
    # Try using the googletrans library first
    try:
        logger.info(f"Attempting to translate text to {target_lang} using googletrans")
        translator = Translator()
        logger.info("Translator instance created")
        translation = translator.translate(text, dest=target_lang, timeout=10)
        logger.info(f"Translation successful using googletrans: {translation.text[:50]}...")
        return translation.text
    except Exception as e:
        logger.error(f"googletrans error: {str(e)}")
        logger.error(f"Error type: {type(e).__name__}")
        logger.error(traceback.format_exc())
        
        # Fallback to a direct API call if googletrans fails
        try:
            logger.info(f"Attempting to translate text to {target_lang} using direct API call")
            # Using a free translation API as fallback
            url = "https://translate.googleapis.com/translate_a/single"
            params = {
                "client": "gtx",
                "sl": "auto",
                "tl": target_lang,
                "dt": "t",
                "q": text
            }
            
            logger.info(f"Making API request to {url}")
            logger.info(f"Request parameters: {json.dumps(params, indent=2)}")
            
            response = requests.get(url, params=params, timeout=10)
            logger.info(f"API Response status code: {response.status_code}")
            logger.info(f"API Response headers: {dict(response.headers)}")
            
            if response.status_code != 200:
                logger.error(f"API error response: {response.text}")
                raise Exception(f"API returned status code {response.status_code}")
            
            response.raise_for_status()
            
            # Parse the response
            data = response.json()
            translated_text = ""
            
            # Extract the translated text from the response
            if not data or not data[0]:
                raise Exception("Invalid response format from translation API")
                
            for item in data[0]:
                if item[0]:
                    translated_text += item[0]
            
            if not translated_text:
                raise Exception("No translation returned from API")
            
            logger.info(f"Translation successful using direct API: {translated_text[:50]}...")
            return translated_text
        except Exception as api_error:
            logger.error(f"API translation error: {str(api_error)}")
            logger.error(f"Error type: {type(api_error).__name__}")
            logger.error(traceback.format_exc())
            # Return the original text as a last resort
            logger.warning(f"Returning original text as fallback")
            return text

def get_or_create_translation(news_item, language_code):
    """
    Get existing translation or create a new one
    """
    try:
        logger.info(f"Getting or creating translation for news {news_item.id} to language {language_code}")
        # Check if translation already exists
        existing_translation = Translation.objects.filter(
            news=news_item,
            language_code=language_code
        ).first()
        
        if existing_translation:
            logger.info(f"Updating existing translation for news {news_item.id} to language {language_code}")
            # Update existing translation
            existing_translation.translated_title = translate_text(news_item.title, language_code)
            existing_translation.translated_subtitle = translate_text(news_item.subtitle, language_code)
            existing_translation.translated_content = translate_text(news_item.news, language_code)
            existing_translation.save()
            return existing_translation
        else:
            logger.info(f"Creating new translation for news {news_item.id} to language {language_code}")
            # Create new translation
            new_translation = Translation(
                news=news_item,
                language_code=language_code,
                translated_title=translate_text(news_item.title, language_code),
                translated_subtitle=translate_text(news_item.subtitle, language_code),
                translated_content=translate_text(news_item.news, language_code)
            )
            new_translation.save()
            return new_translation
    except Exception as e:
        logger.error(f"Error in get_or_create_translation: {str(e)}")
        logger.error(traceback.format_exc())
        # Return a dummy translation to prevent errors
        logger.warning(f"Returning dummy translation for news {news_item.id} to language {language_code}")
        return Translation(
            news=news_item,
            language_code=language_code,
            translated_title=news_item.title,
            translated_subtitle=news_item.subtitle,
            translated_content=news_item.news
        ) 