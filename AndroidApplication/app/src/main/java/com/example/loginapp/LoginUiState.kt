package com.example.loginapp

data class LoginUiState(
    val username: String = "",
    val password: String = "",
    val rememberMe: Boolean = false,
    val isLoading: Boolean = false,
    val isLockedOut: Boolean = false,
    val lockoutMessage: String = "",
    val errorMessage: String = "",
    val loginSuccess: Boolean = false,
    val isOffline: Boolean = false,
    val failureCount: Int = 0
)
