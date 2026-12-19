
import { beforeEach, describe, it, expect, vi } from 'vitest'
import { act, renderHook, waitFor } from '@testing-library/react'
import { getCurrentUser } from 'aws-amplify/auth'
import { Hub } from 'aws-amplify/utils'
import { useAuth } from '../useAuth'

vi.mock('aws-amplify/auth', () => ({
  getCurrentUser: vi.fn(),
}))

vi.mock('aws-amplify/utils', () => ({
  Hub: {
    listen: vi.fn(),
  },
}))

const mockUser = {
  username: 'test-user',
  userId: 'test-123',
  signInDetails: {
    loginId: 'test@example.com',
    authFlowType: 'USER_SRP_AUTH' as const,
  },
}

type AuthCallback = Parameters<typeof Hub.listen>[1]
type AuthEvent = Parameters<AuthCallback>[0]

describe('useAuth.ts', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    vi.mocked(Hub.listen).mockReturnValue(() => {})
  })

  it('starts with a loading state', () => {
    vi.mocked(getCurrentUser).mockImplementation(
      () => new Promise<never>(() => {})
    )

    const { result } = renderHook(() => useAuth())

    expect(result.current.authStatus).toBe('loading')
  })

  it('sets authenticated status when a user is signed in', async () => {
    vi.mocked(getCurrentUser).mockResolvedValue(mockUser)

    const { result } = renderHook(() => useAuth())

    await waitFor(() => {
      expect(result.current.authStatus).toBe('authenticated')
    })
  })

  it('sets unauthenticated status when no user is signed in', async () => {
    vi.mocked(getCurrentUser).mockRejectedValue(
      new Error('User is not authenticated')
    )

    const { result } = renderHook(() => useAuth())

    await waitFor(() => {
      expect(result.current.authStatus).toBe('unauthenticated')
    })
  })

  it('sets unauthenticated status when the user signs out', async () => {
    let authCallback: AuthCallback | undefined

    vi.mocked(Hub.listen).mockImplementation((_channel, callback) => {
      authCallback = callback
      return () => {}
    })

    vi.mocked(getCurrentUser).mockResolvedValue(mockUser)

    const { result } = renderHook(() => useAuth())

    await waitFor(() => {
      expect(result.current.authStatus).toBe('authenticated')
    })

    act(() => {
      authCallback?.({
        channel: 'auth',
        payload: { event: 'signedOut' },
        source: 'test',
      } as AuthEvent)
    })

    expect(result.current.authStatus).toBe('unauthenticated')
  })

  it('rechecks authentication when the user signs in', async () => {
    let authCallback: AuthCallback | undefined

    vi.mocked(Hub.listen).mockImplementation((_channel, callback) => {
      authCallback = callback
      return () => {}
    })

    vi.mocked(getCurrentUser)
      .mockRejectedValueOnce(new Error('User is not authenticated'))
      .mockResolvedValueOnce(mockUser)

    const { result } = renderHook(() => useAuth())

    await waitFor(() => {
      expect(result.current.authStatus).toBe('unauthenticated')
    })

    act(() => {
      authCallback?.({
        channel: 'auth',
        payload: { event: 'signedIn' },
        source: 'test',
      } as AuthEvent)
    })

    await waitFor(() => {
      expect(result.current.authStatus).toBe('authenticated')
    })

    expect(getCurrentUser).toHaveBeenCalledTimes(2)
  })

  it('ignores an outdated authentication result after sign-out', async () => {
    let authCallback: AuthCallback | undefined
    let resolveAuth!: (
      value: Awaited<ReturnType<typeof getCurrentUser>>
    ) => void

    vi.mocked(Hub.listen).mockImplementation((_channel, callback) => {
      authCallback = callback
      return () => {}
    })

    vi.mocked(getCurrentUser).mockImplementation(
      () =>
        new Promise((resolve) => {
          resolveAuth = resolve
        })
    )

    const { result } = renderHook(() => useAuth())

    expect(result.current.authStatus).toBe('loading')

    act(() => {
      authCallback?.({
        channel: 'auth',
        payload: { event: 'signedOut' },
        source: 'test',
      } as AuthEvent)
    })

    expect(result.current.authStatus).toBe('unauthenticated')

    await act(async () => {
      resolveAuth(mockUser)
    })

    expect(result.current.authStatus).toBe('unauthenticated')
  })
})
