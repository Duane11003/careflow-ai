import { useEffect, useState, useRef } from "react";
import { getCurrentUser } from "aws-amplify/auth";
import { Hub } from "aws-amplify/utils";

export type AuthStatus = 'loading' | 'authenticated' | 'unauthenticated' | 'error'

export const useAuth = () => {
    const [authStatus, setAuthStatus] = useState<AuthStatus>('loading')
    const authRequestId = useRef(0)

    useEffect(() => {
        let isActive = true
        const checkAuth = async () => {
            const requestId = ++authRequestId.current
            try {
                await getCurrentUser()
                if (isActive && requestId === authRequestId.current) {

                        setAuthStatus('authenticated')
                }
                
            } catch {
                if (isActive && requestId === authRequestId.current) {
                    setAuthStatus('unauthenticated')
                }
            }
        }
        
        const unsubscribe = Hub.listen('auth', (data) => {
            if (!isActive) return
            const event = data.payload.event
            if (event === 'signedOut') {
                authRequestId.current++
                setAuthStatus('unauthenticated')
            }

            if (event === 'signedIn') {
                checkAuth()
            }
        })

        void checkAuth()
        return () => {
            isActive = false
            ++authRequestId.current
            unsubscribe()
        }

    }, [])

    return { authStatus }
}