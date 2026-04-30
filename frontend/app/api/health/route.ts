/**
 * Health Check Endpoint
 * Used by Docker health checks to verify the frontend is running
 */

import { NextResponse } from 'next/server';

export async function GET() {
  return NextResponse.json(
    {
      status: 'healthy',
      timestamp: new Date().toISOString(),
      service: 'autorpa-frontend',
    },
    { status: 200 }
  );
}
