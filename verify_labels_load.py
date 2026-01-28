import sys
sys.path.insert(0, 'pwa_outfits/pwa_backend')
from ai_models.classifier import GarmentClassifier
c = GarmentClassifier()
print('Garment types count:', len(c.GARMENT_TYPES))
print('Some garment types:', c.GARMENT_TYPES[:12])
print('Colors:', c.COLORS)
