import { signOut } from "aws-amplify/auth";

export const SignOutButton = () => {
    const handleSignOut = async () => {
        try {
            await signOut()
        } catch (error) {
            console.error("Error signing out", error)
        }
    }

    return (
        <button type="button" onClick={handleSignOut}>
            Sign out
        </button>
    )
}