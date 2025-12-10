import mongoose from 'mongoose';

const farmSchema = new mongoose.Schema({
    user: { type: mongoose.Schema.Types.ObjectId, ref: 'User', required: true },
    name: { type: String, required: true },
    location: { type: String }, // Could be geo-coordinates or string
    size: { type: Number }, // In hectares
    soilType: { type: String },
    crops: [{ type: String }]
}, { timestamps: true });

export default mongoose.model('Farm', farmSchema);
