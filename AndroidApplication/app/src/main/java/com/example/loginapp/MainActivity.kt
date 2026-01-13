package com.example.loginapp

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.viewModels
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController

class MainActivity : ComponentActivity() {
    private val viewModel: LoginViewModel by viewModels()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MaterialTheme {
                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = MaterialTheme.colorScheme.background
                ) {
                    LoginAppNavigation(viewModel = viewModel)
                }
            }
        }
    }
}

@Composable
fun LoginAppNavigation(viewModel: LoginViewModel) {
    val navController = rememberNavController()
    val uiState by viewModel.uiState.collectAsState()

    // Navigate to success screen when login is successful
    LaunchedEffect(uiState.loginSuccess) {
        if (uiState.loginSuccess) {
            navController.navigate("success") {
                popUpTo("login") { inclusive = false }
            }
        }
    }

    NavHost(
        navController = navController,
        startDestination = "login"
    ) {
        composable("login") {
            LoginScreen(
                viewModel = viewModel,
                onLoginSuccess = {
                    // Navigation handled by LaunchedEffect
                }
            )
        }
        composable("success") {
            SuccessScreen(
                username = uiState.username,
                onLogout = {
                    viewModel.resetLoginState()
                    navController.popBackStack("login", inclusive = false)
                }
            )
        }
    }
}
