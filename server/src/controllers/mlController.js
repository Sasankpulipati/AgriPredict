import axios from 'axios';
import FormData from 'form-data';
import fs from 'fs';

// ML Service Internal URL
const ML_URL = process.env.ML_SERVICE_URL || 'http://ml_service:8000';

export const predictCrop = async (req, res) => {
    try {
        const response = await axios.post(`${ML_URL}/predict/crop`, req.body);
        res.json(response.data);
    } catch (error) {
        console.error("ML Service Error:", error.message);
        res.status(500).json({ message: 'Prediction service failed', error: error.message });
    }
};

export const predictYield = async (req, res) => {
    try {
        const response = await axios.post(`${ML_URL}/predict/yield`, req.body);
        res.json(response.data);
    } catch (error) {
        res.status(500).json({ message: 'Yield service failed', error: error.message });
    }
};

export const predictDisease = async (req, res) => {
    if (!req.file) {
        return res.status(400).json({ message: 'No image file uploaded' });
    }

    try {
        const form = new FormData();
        // Read file from the path written by multer
        // Note: in docker, paths must match. Multer saves to /app/uploads
        const stream = fs.createReadStream(req.file.path);
        form.append('image', stream, req.file.filename);

        const response = await axios.post(`${ML_URL}/predict/disease`, form, {
            headers: {
                ...form.getHeaders()
            }
        });

        res.json(response.data);
    } catch (error) {
        console.error("ML Disease Error:", error.message);
        res.status(500).json({ message: 'Disease detection failed', error: error.message });
    }
};
