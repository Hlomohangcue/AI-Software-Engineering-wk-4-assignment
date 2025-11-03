"""
Task 1: AI-Powered Code Completion
Comparing AI-suggested vs Manual Implementation for Dictionary Sorting

This module demonstrates different approaches to sorting lists of dictionaries,
comparing AI-generated code with manual implementation.
"""

# =============================================================================
# AI-SUGGESTED IMPLEMENTATION (GitHub Copilot Style)
# =============================================================================

def sort_dicts_ai_suggested(dict_list, key, reverse=False):
    """
    AI-suggested function to sort a list of dictionaries by a specific key.
    
    This implementation follows typical AI code generation patterns:
    - Concise and direct approach
    - Handles basic error cases
    - Uses built-in Python functions optimally
    
    Args:
        dict_list (list): List of dictionaries to sort
        key (str): Key to sort by
        reverse (bool): Whether to sort in descending order
        
    Returns:
        list: Sorted list of dictionaries
        
    Raises:
        ValueError: If key doesn't exist in dictionaries
    """
    if not dict_list:
        return []
    
    # Check if key exists in all dictionaries
    if not all(key in d for d in dict_list):
        raise ValueError(f"Key '{key}' not found in all dictionaries")
    
    # Use built-in sorted function with lambda
    return sorted(dict_list, key=lambda x: x[key], reverse=reverse)


# =============================================================================
# MANUAL IMPLEMENTATION (Human-crafted)
# =============================================================================

def sort_dicts_manual(dict_list, key, reverse=False):
    """
    Manual implementation with comprehensive error handling and flexibility.
    
    This implementation includes:
    - Detailed input validation
    - Support for nested keys (e.g., 'user.name')
    - Custom comparison for different data types
    - Detailed logging and error messages
    
    Args:
        dict_list (list): List of dictionaries to sort
        key (str): Key to sort by (supports nested keys with dot notation)
        reverse (bool): Whether to sort in descending order
        
    Returns:
        list: Sorted list of dictionaries
        
    Raises:
        TypeError: If input is not a list or contains non-dict items
        ValueError: If key doesn't exist or has incompatible types
    """
    # Comprehensive input validation
    if not isinstance(dict_list, list):
        raise TypeError("Input must be a list")
    
    if not dict_list:
        return []
    
    if not all(isinstance(item, dict) for item in dict_list):
        raise TypeError("All items in the list must be dictionaries")
    
    # Support for nested keys (e.g., 'user.name')
    def get_nested_value(dictionary, nested_key):
        """Extract value from nested dictionary using dot notation."""
        keys = nested_key.split('.')
        value = dictionary
        
        for k in keys:
            if not isinstance(value, dict) or k not in value:
                raise ValueError(f"Key path '{nested_key}' not found in dictionary: {dictionary}")
            value = value[k]
        
        return value
    
    # Extract all values to check type consistency
    try:
        values = [get_nested_value(d, key) for d in dict_list]
    except ValueError as e:
        raise ValueError(f"Error accessing key '{key}': {str(e)}")
    
    # Check for type consistency (better sorting behavior)
    value_types = set(type(v) for v in values if v is not None)
    
    if len(value_types) > 1:
        # Convert all values to strings for consistent comparison
        def safe_key_func(d):
            try:
                val = get_nested_value(d, key)
                return str(val) if val is not None else ""
            except:
                return ""
    else:
        # Use direct value extraction for better performance
        def safe_key_func(d):
            try:
                val = get_nested_value(d, key)
                return val if val is not None else (float('-inf') if not reverse else float('inf'))
            except:
                return float('-inf') if not reverse else float('inf')
    
    # Perform sorting with custom key function
    try:
        return sorted(dict_list, key=safe_key_func, reverse=reverse)
    except Exception as e:
        raise ValueError(f"Sorting failed: {str(e)}")


# =============================================================================
# OPTIMIZED HYBRID IMPLEMENTATION
# =============================================================================

def sort_dicts_optimized(dict_list, key, reverse=False, handle_missing='error'):
    """
    Optimized implementation combining AI efficiency with manual robustness.
    
    This version balances performance with error handling:
    - Fast path for simple cases
    - Robust handling for edge cases
    - Configurable missing key behavior
    
    Args:
        dict_list (list): List of dictionaries to sort
        key (str): Key to sort by
        reverse (bool): Whether to sort in descending order
        handle_missing (str): How to handle missing keys ('error', 'skip', 'last')
        
    Returns:
        list: Sorted list of dictionaries
    """
    if not dict_list:
        return []
    
    # Fast path for simple cases (AI-like efficiency)
    if handle_missing == 'error' and all(isinstance(d, dict) and key in d for d in dict_list):
        return sorted(dict_list, key=lambda x: x[key], reverse=reverse)
    
    # Robust path for complex cases
    result = []
    missing_key_items = []
    
    for item in dict_list:
        if not isinstance(item, dict):
            if handle_missing == 'error':
                raise TypeError(f"Expected dictionary, got {type(item)}")
            continue
            
        if key not in item:
            if handle_missing == 'error':
                raise ValueError(f"Key '{key}' not found in dictionary: {item}")
            elif handle_missing == 'skip':
                continue
            else:  # 'last'
                missing_key_items.append(item)
                continue
        
        result.append(item)
    
    # Sort items with the key present
    if result:
        result = sorted(result, key=lambda x: x[key], reverse=reverse)
    
    # Add missing key items at the end
    if handle_missing == 'last':
        result.extend(missing_key_items)
    
    return result


# =============================================================================
# DEMONSTRATION AND TESTING
# =============================================================================

def demonstrate_sorting():
    """Demonstrate all three sorting implementations with various test cases."""
    
    # Test data with different scenarios
    test_cases = [
        {
            'name': 'Simple Employee Data',
            'data': [
                {'name': 'Alice Johnson', 'age': 30, 'salary': 75000, 'department': 'Engineering'},
                {'name': 'Bob Smith', 'age': 25, 'salary': 65000, 'department': 'Marketing'},
                {'name': 'Carol Brown', 'age': 35, 'salary': 85000, 'department': 'Engineering'},
                {'name': 'David Wilson', 'age': 28, 'salary': 70000, 'department': 'Sales'}
            ],
            'sort_key': 'salary'
        },
        {
            'name': 'Mixed Data Types',
            'data': [
                {'id': '001', 'score': 95.5, 'active': True},
                {'id': '002', 'score': 87.2, 'active': False},
                {'id': '003', 'score': 92.8, 'active': True},
            ],
            'sort_key': 'score'
        },
        {
            'name': 'Data with Missing Keys',
            'data': [
                {'name': 'Product A', 'price': 25.99, 'stock': 100},
                {'name': 'Product B', 'stock': 50},  # Missing price
                {'name': 'Product C', 'price': 15.99, 'stock': 75},
            ],
            'sort_key': 'price'
        }
    ]
    
    print("DICTIONARY SORTING COMPARISON DEMONSTRATION")
    print("=" * 60)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\nTest Case {i}: {test_case['name']}")
        print("-" * 40)
        print("Original data:")
        for item in test_case['data']:
            print(f"  {item}")
        
        print(f"\nSorting by '{test_case['sort_key']}':")
        
        # Test AI-suggested implementation
        try:
            ai_result = sort_dicts_ai_suggested(test_case['data'], test_case['sort_key'])
            print(f"✓ AI-suggested result:")
            for item in ai_result:
                print(f"  {item}")
        except Exception as e:
            print(f"✗ AI-suggested failed: {e}")
        
        # Test manual implementation
        try:
            manual_result = sort_dicts_manual(test_case['data'], test_case['sort_key'])
            print(f"✓ Manual result:")
            for item in manual_result:
                print(f"  {item}")
        except Exception as e:
            print(f"✗ Manual failed: {e}")
        
        # Test optimized implementation with different handling
        try:
            optimized_result = sort_dicts_optimized(test_case['data'], test_case['sort_key'], 
                                                  handle_missing='last')
            print(f"✓ Optimized result (missing='last'):")
            for item in optimized_result:
                print(f"  {item}")
        except Exception as e:
            print(f"✗ Optimized failed: {e}")


# =============================================================================
# PERFORMANCE COMPARISON
# =============================================================================

def performance_comparison():
    """Compare performance of different implementations."""
    import time
    import random
    
    # Generate large test dataset
    def generate_test_data(size):
        return [
            {
                'id': i,
                'score': random.randint(1, 100),
                'name': f'Item_{i:04d}',
                'category': random.choice(['A', 'B', 'C', 'D']),
                'value': round(random.uniform(10.0, 1000.0), 2)
            }
            for i in range(size)
        ]
    
    sizes = [100, 1000, 5000]
    implementations = [
        ('AI-suggested', sort_dicts_ai_suggested),
        ('Manual', sort_dicts_manual),
        ('Optimized', sort_dicts_optimized)
    ]
    
    print("\n\nPERFORMANCE COMPARISON")
    print("=" * 60)
    
    for size in sizes:
        print(f"\nDataset size: {size} items")
        print("-" * 30)
        
        test_data = generate_test_data(size)
        
        for name, func in implementations:
            times = []
            
            # Run multiple times for average
            for _ in range(5):
                start_time = time.time()
                try:
                    if name == 'Optimized':
                        result = func(test_data.copy(), 'score', handle_missing='error')
                    else:
                        result = func(test_data.copy(), 'score')
                    end_time = time.time()
                    times.append(end_time - start_time)
                except Exception as e:
                    print(f"  {name}: ERROR - {e}")
                    break
            
            if times:
                avg_time = sum(times) / len(times)
                print(f"  {name}: {avg_time:.4f}s (avg of {len(times)} runs)")


if __name__ == "__main__":
    demonstrate_sorting()
    performance_comparison()