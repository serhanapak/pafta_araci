"""Run the suite with the English interface text; Turkish is tested explicitly.

Preferences (language, recent files) go to a throw-away file so tests never
touch the user's real application settings.
"""
import os
import tempfile

os.environ["SCA_DIL"] = "en"
# Engine messages stay Turkish (the canonical text the tests pin); the English
# engine catalogue is tested explicitly in test_motor_dil.py.
os.environ["SCA_MOTOR_DILI"] = "tr"
os.environ["SCA_AYAR_DOSYASI"] = os.path.join(tempfile.mkdtemp(prefix="sca-ayar-"), "ayarlar.ini")
