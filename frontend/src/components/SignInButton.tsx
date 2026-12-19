import { signInWithRedirect } from "aws-amplify/auth";

export const SignInButton = () => {

    const handleSignIn = async () => {
        try {
            await signInWithRedirect()
        } catch (error) {
            console.error('Sign in failed:', error)
        }
    }

    return (
        <button type="button" onClick={handleSignIn}>
            Sign In
        </button>
    )
}