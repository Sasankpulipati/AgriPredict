import request from 'supertest';
import express from 'express';
import mongoose from 'mongoose';
import authRoutes from '../src/routes/authRoutes.js';
import User from '../src/models/User.js';
import { jest } from '@jest/globals';

const app = express();
app.use(express.json());
app.use('/api/auth', authRoutes);

// Mock Mongoose
jest.mock('../src/models/User.js');

describe('Auth Endpoints', () => {

    beforeEach(() => {
        jest.clearAllMocks();
    });

    it('should register a new user', async () => {
        User.findOne.mockResolvedValue(null);
        User.create.mockResolvedValue({
            _id: '123',
            name: 'Test User',
            email: 'test@example.com',
            role: 'farmer',
            save: jest.fn()
        });

        const res = await request(app)
            .post('/api/auth/register')
            .send({
                name: 'Test User',
                email: 'test@example.com',
                password: 'password123'
            });

        expect(res.statusCode).toEqual(201);
        expect(res.body).toHaveProperty('accessToken');
    });

    it('should not register duplicate user', async () => {
        User.findOne.mockResolvedValue({ email: 'test@example.com' });

        const res = await request(app)
            .post('/api/auth/register')
            .send({
                name: 'Test User',
                email: 'test@example.com',
                password: 'password123'
            });

        expect(res.statusCode).toEqual(400);
    });
});
