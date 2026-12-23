import { createApi, fetchBaseQuery } from "@reduxjs/toolkit/query/react";
import type { Patient } from "../types/patients";
import { fetchAuthSession } from "aws-amplify/auth";

export const patientsApi = createApi({
    reducerPath: 'patientsApi',
    baseQuery: fetchBaseQuery({ 
        
        baseUrl: '/api',
        prepareHeaders: async (headers) => {
            const session = await fetchAuthSession()
            const accessToken = session?.tokens?.accessToken?.toString()
            if (accessToken) {
                headers.set(`Authorization`, `Bearer ${accessToken}`)
            }

            return headers
        }
    
    }),
    endpoints: (build) => ({
        getPatients: build.query<Patient[], void>({ // returnType, queryParam
            query: () => `patients`
        }),
        getPatientsById: build.query<Patient, number>({
            query: (patientId: number) => `patients/${patientId}`
        })
    })
})

export const { useGetPatientsQuery, useGetPatientsByIdQuery } = patientsApi