import express from 'express';
import { predictCrop, predictYield, predictDisease } from '../controllers/mlController.js';
import { protect } from '../middlewares/authMiddleware.js';
import { upload } from '../middlewares/uploadMiddleware.js';

const router = express.Router();

router.post('/crop', protect, predictCrop);
router.post('/yield', protect, predictYield);
router.post('/disease', protect, upload.single('image'), predictDisease);

export default router;
