package com.example.loginapp

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.launchIn
import kotlinx.coroutines.flow.onEach
import kotlinx.coroutines.launch

class LoginViewModel(application: Application) : AndroidViewModel(application) {
    private val authRepository = AuthRepository(application)
    private val networkMonitor = NetworkMonitor(application)

    private val _uiState = MutableStateFlow(LoginUiState())
    val uiState: StateFlow<LoginUiState> = _uiState.asStateFlow()

    init {
        // Monitor network status
        networkMonitor.isOnline
            .onEach { isOnline ->
                _uiState.value = _uiState.value.copy(isOffline = !isOnline)
            }
            .launchIn(viewModelScope)

        // Load saved credentials if remember me was enabled
        viewModelScope.launch {
            val rememberMeEnabled = authRepository.getRememberMeFlag()
            if (rememberMeEnabled) {
            val (savedUsername, savedPassword) = authRepository.getSavedCredentials()
            if (savedUsername != null && savedPassword != null) {
                _uiState.value = _uiState.value.copy(
                    username = savedUsername,
                    password = savedPassword,
                    rememberMe = true
                )
                }
            }

            // Check if account is locked out
            checkLockoutStatus()
        }
    }

    fun updateUsername(username: String) {
        _uiState.value = _uiState.value.copy(
            username = username,
            errorMessage = ""
        )
    }

    fun updatePassword(password: String) {
        _uiState.value = _uiState.value.copy(
            password = password,
            errorMessage = ""
        )
    }

    fun updateRememberMe(remember: Boolean) {
        _uiState.value = _uiState.value.copy(rememberMe = remember)
    }

    fun login() {
        val currentState = _uiState.value

        // Validation
        val validationError = validateInput(currentState.username, currentState.password)
        if (validationError != null) {
            _uiState.value = currentState.copy(errorMessage = validationError)
            return
        }

        // Check if offline
        if (currentState.isOffline) {
            _uiState.value = currentState.copy(
                errorMessage = "No internet connection. Please check your network."
            )
            return
        }

        // Check lockout status
        viewModelScope.launch {
            if (authRepository.isLockedOut()) {
                val remainingTime = authRepository.getRemainingLockoutTime()
                val minutes = (remainingTime / 60000).toInt()
                val seconds = ((remainingTime % 60000) / 1000).toInt()
                _uiState.value = currentState.copy(
                    isLockedOut = true,
                    lockoutMessage = "Account locked. Please try again in $minutes:${String.format("%02d", seconds)}"
                )
                // Start the lockout timer update loop
                startLockoutTimerUpdate()
                return@launch
            }

            // Proceed with login
            _uiState.value = currentState.copy(isLoading = true, errorMessage = "")

            try {
                val result = authRepository.authenticate(
                    currentState.username,
                    currentState.password
                )

                when (result) {
                    is AuthResult.Success -> {
                        // Reset failure count on success
                        authRepository.resetFailureCount()

                        // Save remember me preference with credentials
                        authRepository.saveRememberMe(
                            currentState.username,
                            currentState.password,
                            currentState.rememberMe
                        )

                        // Persist auth token
                        authRepository.saveAuthToken(result.token)

                        _uiState.value = currentState.copy(
                            isLoading = false,
                            loginSuccess = true,
                            errorMessage = "",
                            failureCount = 0,
                            password = "" // Clear password from UI state on success
                        )
                    }

                    is AuthResult.Failure -> {
                        // Increment failure count
                        authRepository.incrementFailureCount()
                        val newFailureCount = authRepository.getFailureCount()

                        if (newFailureCount >= 3) {
                            val remainingTime = authRepository.getRemainingLockoutTime()
                            val minutes = (remainingTime / 60000).toInt()
                            val seconds = ((remainingTime % 60000) / 1000).toInt()
                            _uiState.value = currentState.copy(
                                isLoading = false,
                                isLockedOut = true,
                                lockoutMessage = "Account locked after 3 failed attempts. Please try again in $minutes:${String.format("%02d", seconds)}",
                                failureCount = newFailureCount,
                                errorMessage = ""
                            )
                            // Start the lockout timer update loop
                            startLockoutTimerUpdate()
                        } else {
                            val remainingAttempts = 3 - newFailureCount
                            _uiState.value = currentState.copy(
                                isLoading = false,
                                errorMessage = "${result.message}. $remainingAttempts attempt(s) remaining.",
                                failureCount = newFailureCount
                            )
                        }
                    }
                }
            } catch (e: Exception) {
                _uiState.value = currentState.copy(
                    isLoading = false,
                    errorMessage = "An error occurred: ${e.message}"
                )
            }
        }
    }

    private fun validateInput(username: String, password: String): String? {
        return when {
            username.isBlank() -> "Username cannot be empty"
            password.isBlank() -> "Password cannot be empty"
            password.length < 6 -> "Password must be at least 6 characters"
            else -> null
        }
    }

    private suspend fun checkLockoutStatus() {
        if (authRepository.isLockedOut()) {
            val remainingTime = authRepository.getRemainingLockoutTime()
            val minutes = (remainingTime / 60000).toInt()
            val seconds = ((remainingTime % 60000) / 1000).toInt()
            _uiState.value = _uiState.value.copy(
                isLockedOut = true,
                lockoutMessage = "Account locked. Please try again in $minutes:${String.format("%02d", seconds)}"
            )

            // Start the lockout timer update loop
            startLockoutTimerUpdate()
        } else {
            val failureCount = authRepository.getFailureCount()
            _uiState.value = _uiState.value.copy(failureCount = failureCount)
        }
    }

    private fun startLockoutTimerUpdate() {
            viewModelScope.launch {
                while (authRepository.isLockedOut()) {
                    kotlinx.coroutines.delay(1000)
                    val remaining = authRepository.getRemainingLockoutTime()
                    if (remaining > 0) {
                        val mins = (remaining / 60000).toInt()
                        val secs = ((remaining % 60000) / 1000).toInt()
                        _uiState.value = _uiState.value.copy(
                            lockoutMessage = "Account locked. Please try again in $mins:${String.format("%02d", secs)}"
                        )
                    } else {
                        _uiState.value = _uiState.value.copy(
                            isLockedOut = false,
                        lockoutMessage = "",
                        failureCount = 0
                        )
                    // Clear lockout timestamp and failure count
                    authRepository.resetFailureCount()
                        break
                }
            }
        }
    }

    fun resetLoginState() {
        viewModelScope.launch {
            // Clear auth token on logout
            authRepository.clearAuthToken()
            
            // Check the persisted rememberMe flag, not the UI state
            // The UI state might not reflect the persisted value correctly
            val rememberMeEnabled = authRepository.getRememberMeFlag()
            
            // If remember me is not enabled, clear saved credentials
            if (!rememberMeEnabled) {
                authRepository.saveRememberMe("", "", false)
            }
            
            // Reload credentials if remember me is enabled
            if (rememberMeEnabled) {
                val (savedUsername, savedPassword) = authRepository.getSavedCredentials()
                if (savedUsername != null && savedPassword != null) {
                    _uiState.value = _uiState.value.copy(
                        username = savedUsername,
                        password = savedPassword,
                        rememberMe = true,
                        loginSuccess = false,
                        errorMessage = ""
                    )
                } else {
                    _uiState.value = _uiState.value.copy(
                        loginSuccess = false,
                        errorMessage = "",
                        password = ""
                    )
                }
            } else {
        _uiState.value = _uiState.value.copy(
            loginSuccess = false,
            errorMessage = "",
            password = ""
        )
            }
        }
    }
}
