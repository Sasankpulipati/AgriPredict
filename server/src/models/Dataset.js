import mongoose from 'mongoose';

const datasetSchema = new mongoose.Schema({
    uploader: { type: mongoose.Schema.Types.ObjectId, ref: 'User', required: true },
    filename: { type: String, required: true },
    originalName: { type: String, required: true },
    path: { type: String, required: true },
    description: { type: String },
    rowCount: { type: Number }
}, { timestamps: true });

export default mongoose.model('Dataset', datasetSchema);
