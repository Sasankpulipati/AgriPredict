import express from 'express';
import Farm from '../models/Farm.js';
import { protect } from '../middlewares/authMiddleware.js';

const router = express.Router();

// Get user farms
router.get('/', protect, async (req, res) => {
    const farms = await Farm.find({ user: req.user._id });
    res.json(farms);
});

// Add farm
router.post('/', protect, async (req, res) => {
    try {
        const farm = new Farm({
            user: req.user._id,
            ...req.body
        });
        const createdFarm = await farm.save();
        res.status(201).json(createdFarm);
    } catch (error) {
        res.status(400).json({ message: error.message });
    }
});

export default router;
