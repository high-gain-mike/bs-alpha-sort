#!/usr/bin/env python3
"""
Beat Saber Playlist Alphabetizer
Sorts songs in a Beat Saber playlist file (.bplist) alphabetically
"""

import argparse
import sys
import os
import json
from typing import Optional, Dict, List

__version__ = "0.0.1"

def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="Alphabetize songs in a Beat Saber playlist file",
        prog="bs-alpha-sort"
    )
    
    parser.add_argument(
        "-i", "--input",
        type=str,
        required=True,
        help="Input playlist file (.bplist)"
    )
    
    parser.add_argument(
        "-o", "--output",
        type=str,
        required=True,
        help="Output playlist file (.bplist)"
    )
    
    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"%(prog)s {__version__}"
    )
    
    return parser.parse_args()

def validate_files(input_file: str, output_file: str) -> bool:
    """Validate input and output file paths"""
    # Check if input file exists
    if not os.path.isfile(input_file):
        print(f"Error: Input file '{input_file}' does not exist.", file=sys.stderr)
        return False
    
    # Check if input file has correct extension
    if not input_file.lower().endswith('.bplist'):
        print(f"Warning: Input file '{input_file}' does not have .bplist extension.")
    
    # Check if output directory exists (create if it doesn't)
    output_dir = os.path.dirname(output_file)
    if output_dir and not os.path.exists(output_dir):
        try:
            os.makedirs(output_dir, exist_ok=True)
            print(f"Created output directory: {output_dir}")
        except OSError as e:
            print(f"Error: Cannot create output directory '{output_dir}': {e}", file=sys.stderr)
            return False
    
    return True

def load_playlist(file_path: str) -> Optional[Dict]:
    try:
        print(f"Loading playlist from: {file_path}")
        with open(file_path, 'r', encoding='utf-8') as f:
            playlist_data = json.load(f)
        
        # Validate required structure
        if 'songs' not in playlist_data:
            print("Error: Playlist file missing 'songs' field.", file=sys.stderr)
            return None
        
        if not isinstance(playlist_data['songs'], list):
            print("Error: 'songs' field must be a list.", file=sys.stderr)
            return None
        
        song_count = len(playlist_data['songs'])
        print(f"Found {song_count} song{'s' if song_count != 1 else ''} in playlist")
        
        return playlist_data
        
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in playlist file: {e}", file=sys.stderr)
        return None
    except FileNotFoundError:
        print(f"Error: Playlist file '{file_path}' not found.", file=sys.stderr)
        return None
    except Exception as e:
        print(f"Error: Failed to load playlist file: {e}", file=sys.stderr)
        return None

def alphabetize_songs(playlist_data: Dict) -> Dict:
    print("Alphabetizing songs by Title...")
    
    # Create a copy to avoid modifying the original
    sorted_playlist = playlist_data.copy()
    
    # Sort songs by songName (case-insensitive)
    sorted_playlist['songs'] = sorted(
        playlist_data['songs'],
        key=lambda song: song.get('songName', '').lower()
    )
    
    # Print before and after for verification
    original_order = [song.get('songName', 'Unknown') for song in playlist_data['songs']]
    sorted_order = [song.get('songName', 'Unknown') for song in sorted_playlist['songs']]
    
    print("\nOriginal order:")
    for i, name in enumerate(original_order, 1):
        print(f"  {i}. {name}")
    
    print("\nSorted order:")
    for i, name in enumerate(sorted_order, 1):
        print(f"  {i}. {name}")
    
    return sorted_playlist

def save_playlist(playlist_data: Dict, file_path: str) -> bool:

    try:
        print(f"Saving sorted playlist to: {file_path}")
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(playlist_data, f, indent=2, ensure_ascii=False)
        
        print("Playlist saved successfully!")
        return True
        
    except Exception as e:
        print(f"Error: Failed to save playlist file: {e}", file=sys.stderr)
        return False

def main():

    try:
        args = parse_arguments()
        
        # Validate input and output files
        if not validate_files(args.input, args.output):
            sys.exit(1)
        
        # Load the playlist
        playlist_data = load_playlist(args.input)
        if playlist_data is None:
            print("Error: Failed to load playlist file.", file=sys.stderr)
            sys.exit(1)
        
        # Alphabetize the songs
        sorted_playlist = alphabetize_songs(playlist_data)
        
        # Save the sorted playlist
        if not save_playlist(sorted_playlist, args.output):
            print("Error: Failed to save sorted playlist.", file=sys.stderr)
            sys.exit(1)
        
        print(f"Successfully alphabetized playlist and saved to '{args.output}'")
        
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
