package com.example.loginapp

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.map

private val Context.dataStore: DataStore<Preferences> by preferencesDataStore(name = "auth_preferences")

class AuthRepository(private val context: Context) {
    private val dataStore = context.dataStore

    companion object {
        private val REMEMBER_ME_KEY = booleanPreferencesKey("remember_me")
        private val SAVED_USERNAME_KEY = stringPreferencesKey("saved_username")
        private val SAVED_PASSWORD_KEY = stringPreferencesKey("saved_password")
        private val AUTH_TOKEN_KEY = stringPreferencesKey("auth_token")
        private val FAILURE_COUNT_KEY = stringPreferencesKey("failure_count")
        private val LOCKOUT_TIMESTAMP_KEY = stringPreferencesKey("lockout_timestamp")
        
        private const val MAX_FAILURE_ATTEMPTS = 3
        private const val LOCKOUT_DURATION_MS = 1 * 60 * 1000L // 1 minutes
    }

    suspend fun authenticate(username: String, password: String): AuthResult {
        // Simulate network delay
        kotlinx.coroutines.delay(1000)
        
        // Mock authentication - require specific credentials for testing
        // Valid credentials: username="admin", password="password123"
        // Any other combination will fail to test failure count
        val validUsername = "admin"
        val validPassword = "password123"
        
        return if (username == validUsername && password == validPassword) {
            // Generate a mock auth token on successful login
            val token = "auth_token_${System.currentTimeMillis()}_${username}"
            AuthResult.Success(token)
        } else {
            AuthResult.Failure("Invalid username or password")
        }
    }

    suspend fun getFailureCount(): Int {
        return dataStore.data.first()[FAILURE_COUNT_KEY]
            ?.toIntOrNull() ?: 0
    }

    suspend fun incrementFailureCount() {
        dataStore.edit { preferences ->
            val currentCount = preferences[FAILURE_COUNT_KEY]
                ?.toIntOrNull() ?: 0
            preferences[FAILURE_COUNT_KEY] = (currentCount + 1).toString()
            
            // If we've reached max failures, set lockout timestamp
            if (currentCount + 1 >= MAX_FAILURE_ATTEMPTS) {
                preferences[LOCKOUT_TIMESTAMP_KEY] = 
                    System.currentTimeMillis().toString()
            }
        }
    }

    suspend fun resetFailureCount() {
        dataStore.edit { preferences ->
            preferences.remove(FAILURE_COUNT_KEY)
            preferences.remove(LOCKOUT_TIMESTAMP_KEY)
        }
    }

    suspend fun isLockedOut(): Boolean {
        val timestamp = dataStore.data.first()[LOCKOUT_TIMESTAMP_KEY]
            ?.toLongOrNull() ?: return false
        
        val elapsed = System.currentTimeMillis() - timestamp
        return elapsed < LOCKOUT_DURATION_MS
    }

    suspend fun getRemainingLockoutTime(): Long {
        val timestamp = dataStore.data.first()[LOCKOUT_TIMESTAMP_KEY]
            ?.toLongOrNull() ?: return 0
        
        val elapsed = System.currentTimeMillis() - timestamp
        val remaining = LOCKOUT_DURATION_MS - elapsed
        return if (remaining > 0) remaining else 0
    }

    suspend fun saveRememberMe(username: String, password: String, remember: Boolean) {
        dataStore.edit { preferences ->
            preferences[REMEMBER_ME_KEY] = remember
            if (remember) {
                preferences[SAVED_USERNAME_KEY] = username
                preferences[SAVED_PASSWORD_KEY] = password
            } else {
                preferences.remove(SAVED_USERNAME_KEY)
                preferences.remove(SAVED_PASSWORD_KEY)
                preferences.remove(AUTH_TOKEN_KEY)
            }
        }
    }

    suspend fun saveAuthToken(token: String) {
        dataStore.edit { preferences ->
            preferences[AUTH_TOKEN_KEY] = token
        }
    }

    suspend fun getAuthToken(): String? {
        return dataStore.data.first()[AUTH_TOKEN_KEY]
    }

    suspend fun clearAuthToken() {
        dataStore.edit { preferences ->
            preferences.remove(AUTH_TOKEN_KEY)
        }
    }

    val rememberMeFlow: Flow<Boolean> = dataStore.data.map { preferences ->
        preferences[REMEMBER_ME_KEY] ?: false
    }

    suspend fun getSavedUsername(): String? {
        return dataStore.data.first()[SAVED_USERNAME_KEY]
    }

    suspend fun getSavedPassword(): String? {
        return dataStore.data.first()[SAVED_PASSWORD_KEY]
    }

    suspend fun getSavedCredentials(): Pair<String?, String?> {
        val prefs = dataStore.data.first()
        return Pair(
            prefs[SAVED_USERNAME_KEY],
            prefs[SAVED_PASSWORD_KEY]
        )
    }

    suspend fun getRememberMeFlag(): Boolean {
        return dataStore.data.first()[REMEMBER_ME_KEY] ?: false
    }
}

sealed class AuthResult {
    data class Success(val token: String) : AuthResult()
    data class Failure(val message: String) : AuthResult()
}
